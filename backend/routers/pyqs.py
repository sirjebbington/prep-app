from __future__ import annotations

from collections import defaultdict
from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.db import get_db
from backend.models import Card, Pyq, SyllabusNode
from backend.routers.exams import get_active_exam
from backend.schemas import CardOut, PyqOut
from backend.security import require_user
from backend.services.srs import _descendant_topic_ids, serialize_card
from backend.utils import content_hash

router = APIRouter(prefix="/pyqs", tags=["pyqs"])


def _serialize_pyq(p: Pyq, nodes_by_id: dict[str, SyllabusNode]) -> PyqOut:
    topic = nodes_by_id.get(p.topic_id) if p.topic_id else None
    return PyqOut(
        id=p.id,
        exam_id=p.exam_id,
        topic_id=p.topic_id,
        topic_title=topic.title if topic else "",
        year=p.year,
        paper_code=p.paper_code,
        subject=p.subject,
        question_text=p.question_text,
        options=list(p.options_json or []),
        correct_option_index=p.correct_option_index,
        explanation=p.explanation,
        source_note=p.source_note,
        is_bookmarked=p.is_bookmarked,
        converted_card_id=p.converted_card_id,
    )


@router.get("", response_model=list[PyqOut])
def list_pyqs(
    paper: Optional[str] = None,
    subject: Optional[str] = None,
    topic: Optional[str] = None,
    year: Optional[int] = None,
    bookmarked: Optional[bool] = None,
    _role: str = Depends(require_user),
    db: Session = Depends(get_db),
) -> list[PyqOut]:
    exam = get_active_exam(db)
    nodes = list(
        db.execute(select(SyllabusNode).where(SyllabusNode.exam_id == exam.id)).scalars().all()
    )
    nodes_by_id = {n.id: n for n in nodes}

    def _norm(raw: str) -> str:
        prefix = f"{exam.id}:"
        return raw if raw.startswith(prefix) else f"{prefix}{raw}"

    stmt = select(Pyq).where(Pyq.exam_id == exam.id)
    if paper:
        stmt = stmt.where(Pyq.paper_code == paper)
    if year is not None:
        stmt = stmt.where(Pyq.year == year)
    if bookmarked is True:
        stmt = stmt.where(Pyq.is_bookmarked.is_(True))

    if topic:
        allowed = _descendant_topic_ids(nodes, _norm(topic))
        stmt = stmt.where(Pyq.topic_id.in_(allowed))
    elif subject:
        s_full = _norm(subject)
        if s_full in nodes_by_id:
            allowed = _descendant_topic_ids(nodes, s_full)
            stmt = stmt.where(Pyq.topic_id.in_(allowed))
        else:
            stmt = stmt.where(Pyq.subject == subject)

    rows = db.execute(stmt.order_by(Pyq.year.desc(), Pyq.id.asc())).scalars().all()
    return [_serialize_pyq(r, nodes_by_id) for r in rows]


@router.get("/meta")
def pyqs_meta(
    _role: str = Depends(require_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    exam = get_active_exam(db)
    rows = db.execute(select(Pyq).where(Pyq.exam_id == exam.id)).scalars().all()
    years = sorted({r.year for r in rows}, reverse=True)
    by_paper: dict[str, int] = defaultdict(int)
    for r in rows:
        by_paper[r.paper_code] += 1
    return {
        "years": years,
        "papers": [{"paper_code": k, "count": v} for k, v in sorted(by_paper.items())],
        "total": len(rows),
    }


@router.post("/{pyq_id}/bookmark")
def toggle_pyq_bookmark(
    pyq_id: int,
    _role: str = Depends(require_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    pyq = db.get(Pyq, pyq_id)
    if pyq is None:
        raise HTTPException(status_code=404, detail="PYQ not found")
    pyq.is_bookmarked = not pyq.is_bookmarked
    db.commit()
    return {"id": pyq.id, "is_bookmarked": pyq.is_bookmarked}


@router.post("/{pyq_id}/to-card", response_model=CardOut)
def convert_pyq_to_card(
    pyq_id: int,
    _role: str = Depends(require_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    pyq = db.get(Pyq, pyq_id)
    if pyq is None:
        raise HTTPException(status_code=404, detail="PYQ not found")

    if pyq.converted_card_id:
        existing = db.get(Card, pyq.converted_card_id)
        if existing is not None:
            topic = db.get(SyllabusNode, existing.topic_id)
            return serialize_card(existing, topic)

    options = list(pyq.options_json or [])
    back = str(options[pyq.correct_option_index]) if 0 <= pyq.correct_option_index < len(options) else ""
    ch = content_hash("mcq", pyq.question_text, back)

    existing_same = db.execute(
        select(Card).where(Card.exam_id == pyq.exam_id, Card.content_hash == ch)
    ).scalars().first()
    if existing_same is not None:
        pyq.converted_card_id = existing_same.id
        db.commit()
        topic = db.get(SyllabusNode, existing_same.topic_id)
        return serialize_card(existing_same, topic)

    topic_id = pyq.topic_id
    if not topic_id:
        fallback = (
            db.execute(
                select(SyllabusNode).where(
                    SyllabusNode.exam_id == pyq.exam_id,
                    SyllabusNode.level == "topic",
                    SyllabusNode.paper_code == pyq.paper_code,
                )
            )
            .scalars()
            .first()
        )
        if fallback is None:
            fallback = (
                db.execute(
                    select(SyllabusNode).where(
                        SyllabusNode.exam_id == pyq.exam_id,
                        SyllabusNode.level == "topic",
                    )
                )
                .scalars()
                .first()
            )
        if fallback is None:
            raise HTTPException(status_code=400, detail="No syllabus topic available for card conversion")
        topic_id = fallback.id

    card = Card(
        exam_id=pyq.exam_id,
        topic_id=topic_id,
        card_type="mcq",
        front=pyq.question_text,
        back=back,
        options_json=options,
        correct_option_index=pyq.correct_option_index,
        explanation=pyq.explanation,
        is_current_affairs=False,
        source_ref=f"pyq:{pyq.id}",
        tags_json=["pyq"],
        status="published",
        content_hash=ch,
    )
    db.add(card)
    db.flush()
    pyq.converted_card_id = card.id
    db.commit()

    topic = db.get(SyllabusNode, card.topic_id)
    return serialize_card(card, topic)
