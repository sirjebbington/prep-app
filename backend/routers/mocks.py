from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.db import get_db
from backend.models import Card, MockAttempt, Pyq, SyllabusNode
from backend.routers.exams import get_active_exam
from backend.schemas import MockQuestionOut, MockStartIn, MockStartOut, MockSubmitIn
from backend.security import require_user
from backend.services import scoring
from backend.services.srs import _descendant_topic_ids

router = APIRouter(prefix="/mocks", tags=["mocks"])


def _paper_cfg(exam_config: dict[str, Any], paper_code: str | None) -> dict[str, Any] | None:
    if not paper_code:
        return None
    for p in exam_config.get("papers") or []:
        if p.get("code") == paper_code:
            return p
    return None


@router.post("/start", response_model=MockStartOut)
def start_mock(
    payload: MockStartIn,
    _role: str = Depends(require_user),
    db: Session = Depends(get_db),
) -> MockStartOut:
    exam = get_active_exam(db)
    nodes = list(
        db.execute(select(SyllabusNode).where(SyllabusNode.exam_id == exam.id)).scalars().all()
    )
    nodes_by_id = {n.id: n for n in nodes}

    questions: list[MockQuestionOut] = []

    if payload.mode == "pyq_paper":
        stmt = select(Pyq).where(Pyq.exam_id == exam.id)
        if payload.paper_code:
            stmt = stmt.where(Pyq.paper_code == payload.paper_code)
        if payload.year is not None:
            stmt = stmt.where(Pyq.year == payload.year)
        rows = list(db.execute(stmt.order_by(Pyq.id.asc())).scalars().all())
        p_cfg = _paper_cfg(exam.config_json or {}, payload.paper_code)
        max_q = int(p_cfg["questions"]) if p_cfg and payload.count == 20 else payload.count
        for p in rows[:max_q]:
            t = nodes_by_id.get(p.topic_id) if p.topic_id else None
            questions.append(
                MockQuestionOut(
                    ref=f"pyq:{p.id}",
                    question_text=p.question_text,
                    options=list(p.options_json or []),
                    subject=p.subject,
                    topic_title=t.title if t else "",
                )
            )
    elif payload.mode == "topic_drill":
        prefix = f"{exam.id}:"
        allowed: set[str] | None = None
        if payload.topic_id:
            tid = payload.topic_id if payload.topic_id.startswith(prefix) else f"{prefix}{payload.topic_id}"
            allowed = _descendant_topic_ids(nodes, tid)
        elif payload.paper_code:
            allowed = {n.id for n in nodes if n.paper_code == payload.paper_code}

        pyq_stmt = select(Pyq).where(Pyq.exam_id == exam.id)
        if allowed is not None:
            pyq_stmt = pyq_stmt.where(Pyq.topic_id.in_(allowed))
        pyq_rows = list(db.execute(pyq_stmt.order_by(Pyq.id.asc())).scalars().all())
        for p in pyq_rows[: payload.count]:
            t = nodes_by_id.get(p.topic_id) if p.topic_id else None
            questions.append(
                MockQuestionOut(
                    ref=f"pyq:{p.id}",
                    question_text=p.question_text,
                    options=list(p.options_json or []),
                    subject=p.subject,
                    topic_title=t.title if t else "",
                )
            )

        if len(questions) < payload.count:
            rem = payload.count - len(questions)
            c_stmt = select(Card).where(
                Card.exam_id == exam.id,
                Card.status == "published",
                Card.card_type == "mcq",
            )
            if allowed is not None:
                c_stmt = c_stmt.where(Card.topic_id.in_(allowed))
            card_rows = list(db.execute(c_stmt.order_by(Card.created_at.desc())).scalars().all())
            for c in card_rows[:rem]:
                if not c.options_json or c.correct_option_index is None:
                    continue
                t = nodes_by_id.get(c.topic_id)
                subj = nodes_by_id.get(t.parent_id) if t and t.parent_id else None
                questions.append(
                    MockQuestionOut(
                        ref=f"card:{c.id}",
                        question_text=c.front,
                        options=list(c.options_json),
                        subject=subj.title if subj else "",
                        topic_title=t.title if t else "",
                    )
                )
    else:  # ca_drill
        c_rows = list(
            db.execute(
                select(Card)
                .where(
                    Card.exam_id == exam.id,
                    Card.status == "published",
                    Card.card_type == "mcq",
                    Card.is_current_affairs.is_(True),
                )
                .order_by(Card.event_month.desc(), Card.created_at.desc())
            )
            .scalars()
            .all()
        )
        for c in c_rows[: payload.count]:
            if not c.options_json or c.correct_option_index is None:
                continue
            t = nodes_by_id.get(c.topic_id)
            questions.append(
                MockQuestionOut(
                    ref=f"card:{c.id}",
                    question_text=c.front,
                    options=list(c.options_json),
                    subject="Current Affairs",
                    topic_title=t.title if t else "",
                )
            )

    if not questions:
        raise HTTPException(
            status_code=404,
            detail="No questions found for the selected mock parameters.",
        )

    p_cfg = _paper_cfg(exam.config_json or {}, payload.paper_code)
    if p_cfg and len(questions) >= int(p_cfg.get("questions", 100)):
        duration_sec = int(p_cfg["duration_min"]) * 60
        full_paper = True
    elif p_cfg:
        duration_sec = len(questions) * int(p_cfg.get("sec_per_question", 54))
        full_paper = False
    else:
        duration_sec = len(questions) * 54
        full_paper = False

    return MockStartOut(
        mode=payload.mode,
        paper_code=payload.paper_code,
        year=payload.year,
        duration_sec=duration_sec,
        full_paper=full_paper,
        negative_marking=exam.negative_marking,
        questions=questions,
    )


@router.post("/submit")
def submit_mock(
    payload: MockSubmitIn,
    _role: str = Depends(require_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    exam = get_active_exam(db)
    if not payload.refs:
        raise HTTPException(status_code=400, detail="refs list cannot be empty")

    nodes = list(
        db.execute(select(SyllabusNode).where(SyllabusNode.exam_id == exam.id)).scalars().all()
    )
    nodes_by_id = {n.id: n for n in nodes}

    score_items: list[dict[str, Any]] = []
    review_items: list[dict[str, Any]] = []

    for ref in payload.refs:
        ans_obj = payload.answers.get(ref)
        selected = ans_obj.selected if ans_obj is not None else None

        if ref.startswith("pyq:"):
            try:
                pid = int(ref.split(":", 1)[1])
            except ValueError as exc:
                raise HTTPException(status_code=400, detail=f"Invalid ref: {ref}") from exc
            p = db.get(Pyq, pid)
            if p is None:
                continue
            t = nodes_by_id.get(p.topic_id) if p.topic_id else None
            is_corr = (selected is not None) and (int(selected) == int(p.correct_option_index))
            score_items.append({"selected": selected, "correct": p.correct_option_index})
            review_items.append(
                {
                    "ref": ref,
                    "pyq_id": p.id,
                    "question_text": p.question_text,
                    "options": list(p.options_json or []),
                    "selected": selected,
                    "correct_option_index": p.correct_option_index,
                    "is_correct": is_corr if selected is not None else None,
                    "explanation": p.explanation,
                    "subject": p.subject,
                    "topic_id": p.topic_id,
                    "topic_title": t.title if t else "",
                }
            )
        elif ref.startswith("card:"):
            cid = ref.split(":", 1)[1]
            c = db.get(Card, cid)
            if c is None or c.correct_option_index is None:
                continue
            t = nodes_by_id.get(c.topic_id)
            subj = nodes_by_id.get(t.parent_id) if t and t.parent_id else None
            is_corr = (selected is not None) and (int(selected) == int(c.correct_option_index))
            score_items.append({"selected": selected, "correct": c.correct_option_index})
            review_items.append(
                {
                    "ref": ref,
                    "pyq_id": None,
                    "question_text": c.front,
                    "options": list(c.options_json or []),
                    "selected": selected,
                    "correct_option_index": c.correct_option_index,
                    "is_correct": is_corr if selected is not None else None,
                    "explanation": c.explanation,
                    "subject": subj.title if subj else "Current Affairs",
                    "topic_id": c.topic_id,
                    "topic_title": t.title if t else "",
                }
            )

    if not score_items:
        raise HTTPException(status_code=400, detail="No valid questions resolved from refs")

    nm = float(exam.negative_marking)
    sc = scoring.score(score_items, negative_marking=nm)
    max_marks = float(len(score_items))
    pct = round((sc["net_score"] / max_marks) * 100.0, 2) if max_marks > 0 else 0.0
    pct_map = (exam.config_json or {}).get("sectional_qualifying_pct") or {}
    sectional = scoring.sectional_check(sc["net_score"], max_marks, pct_map)
    tb = scoring.topic_breakdown(review_items, negative_marking=nm)
    sb = scoring.section_breakdown(review_items, negative_marking=nm)

    attempt = MockAttempt(
        exam_id=exam.id,
        mode=payload.mode,
        paper_code=payload.paper_code,
        year=payload.year,
        total_questions=len(score_items),
        attempted=sc["attempted"],
        correct=sc["correct"],
        wrong=sc["wrong"],
        skipped=sc["skipped"],
        net_score=sc["net_score"],
        duration_sec=payload.duration_sec,
        answers_json={
            "refs": payload.refs,
            "answers": {k: v.model_dump() for k, v in payload.answers.items()},
            "max_marks": max_marks,
            "percentage": pct,
            "negative_marking": nm,
            "sectional": sectional,
            "topic_breakdown": tb,
            "section_breakdown": sb,
            "review": review_items,
        },
    )
    db.add(attempt)
    db.commit()
    db.refresh(attempt)

    return {
        "id": attempt.id,
        "mode": attempt.mode,
        "paper_code": attempt.paper_code,
        "year": attempt.year,
        "total_questions": attempt.total_questions,
        "attempted": attempt.attempted,
        "correct": attempt.correct,
        "wrong": attempt.wrong,
        "skipped": attempt.skipped,
        "net_score": attempt.net_score,
        "max_marks": max_marks,
        "percentage": pct,
        "negative_marking": nm,
        "duration_sec": attempt.duration_sec,
        "sectional": sectional,
        "topic_breakdown": tb,
        "section_breakdown": sb,
        "review": review_items,
        "created_at": attempt.created_at.isoformat(),
    }


@router.get("")
def list_mocks(
    _role: str = Depends(require_user),
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    exam = get_active_exam(db)
    rows = (
        db.execute(
            select(MockAttempt)
            .where(MockAttempt.exam_id == exam.id)
            .order_by(MockAttempt.created_at.desc())
            .limit(50)
        )
        .scalars()
        .all()
    )
    return [
        {
            "id": m.id,
            "mode": m.mode,
            "paper_code": m.paper_code,
            "year": m.year,
            "total_questions": m.total_questions,
            "attempted": m.attempted,
            "correct": m.correct,
            "wrong": m.wrong,
            "skipped": m.skipped,
            "net_score": m.net_score,
            "max_marks": (m.answers_json or {}).get("max_marks", m.total_questions),
            "percentage": (m.answers_json or {}).get("percentage", 0.0),
            "duration_sec": m.duration_sec,
            "created_at": m.created_at.isoformat(),
        }
        for m in rows
    ]


@router.get("/{attempt_id}")
def get_mock_detail(
    attempt_id: int,
    _role: str = Depends(require_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    m = db.get(MockAttempt, attempt_id)
    if m is None:
        raise HTTPException(status_code=404, detail="Mock attempt not found")
    data = dict(m.answers_json or {})
    return {
        "id": m.id,
        "mode": m.mode,
        "paper_code": m.paper_code,
        "year": m.year,
        "total_questions": m.total_questions,
        "attempted": m.attempted,
        "correct": m.correct,
        "wrong": m.wrong,
        "skipped": m.skipped,
        "net_score": m.net_score,
        "max_marks": data.get("max_marks", m.total_questions),
        "percentage": data.get("percentage", 0.0),
        "negative_marking": data.get("negative_marking", 0.25),
        "duration_sec": m.duration_sec,
        "sectional": data.get("sectional", []),
        "topic_breakdown": data.get("topic_breakdown", []),
        "section_breakdown": data.get("section_breakdown", []),
        "review": data.get("review", []),
        "created_at": m.created_at.isoformat(),
    }
