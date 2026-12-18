from __future__ import annotations

from collections import defaultdict
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.db import get_db
from backend.models import Card, Exam, Pyq, StudyResource, SyllabusNode
from backend.schemas import ExamDetailOut, ExamSummaryOut, SyllabusTreeNodeOut
from backend.security import require_user
from backend.services.stats import topic_mastery_map

router = APIRouter(tags=["exams"])


def get_active_exam(db: Session) -> Exam:
    exam = db.execute(select(Exam).where(Exam.is_active.is_(True))).scalars().first()
    if exam is None:
        raise HTTPException(
            status_code=404,
            detail="No active exam; run python -m backend.cli init-db --seed",
        )
    return exam


@router.get("/exams", response_model=list[ExamSummaryOut])
def list_exams(
    _role: str = Depends(require_user),
    db: Session = Depends(get_db),
) -> list[ExamSummaryOut]:
    exams = db.execute(select(Exam).order_by(Exam.is_active.desc(), Exam.name.asc())).scalars().all()
    return [
        ExamSummaryOut(
            id=e.id,
            name=e.name,
            code=e.code,
            is_active=e.is_active,
            negative_marking=e.negative_marking,
            total_written_marks=e.total_written_marks,
        )
        for e in exams
    ]


@router.get("/exams/active", response_model=ExamDetailOut)
def active_exam(
    _role: str = Depends(require_user),
    db: Session = Depends(get_db),
) -> ExamDetailOut:
    e = get_active_exam(db)
    return ExamDetailOut(
        id=e.id,
        name=e.name,
        code=e.code,
        is_active=e.is_active,
        negative_marking=e.negative_marking,
        total_written_marks=e.total_written_marks,
        config=dict(e.config_json or {}),
        prep_guide_markdown=e.prep_guide_markdown,
    )


@router.get("/syllabus", response_model=list[SyllabusTreeNodeOut])
def get_syllabus(
    _role: str = Depends(require_user),
    db: Session = Depends(get_db),
) -> list[SyllabusTreeNodeOut]:
    exam = get_active_exam(db)
    nodes = list(
        db.execute(
            select(SyllabusNode)
            .where(SyllabusNode.exam_id == exam.id)
            .order_by(SyllabusNode.order_index.asc())
        )
        .scalars()
        .all()
    )
    cards = list(
        db.execute(select(Card).where(Card.exam_id == exam.id, Card.status == "published"))
        .scalars()
        .all()
    )
    pyqs = list(db.execute(select(Pyq).where(Pyq.exam_id == exam.id)).scalars().all())
    from backend.routers.resources import ensure_resources_table

    ensure_resources_table(db)
    resources = list(
        db.execute(select(StudyResource).where(StudyResource.exam_id == exam.id)).scalars().all()
    )

    card_counts: dict[str, int] = defaultdict(int)
    for c in cards:
        card_counts[c.topic_id] += 1

    pyq_counts: dict[str, int] = defaultdict(int)
    for p in pyqs:
        if p.topic_id:
            pyq_counts[p.topic_id] += 1

    resource_counts: dict[str, int] = defaultdict(int)
    for r in resources:
        if r.node_id:
            resource_counts[r.node_id] += 1

    mastery = topic_mastery_map(cards)
    children_map: dict[str | None, list[SyllabusNode]] = defaultdict(list)
    for n in nodes:
        children_map[n.parent_id].append(n)

    def _build(node: SyllabusNode) -> tuple[SyllabusTreeNodeOut, int, float]:
        child_nodes = sorted(children_map.get(node.id, []), key=lambda x: x.order_index)
        built_children: list[SyllabusTreeNodeOut] = []
        total_cards = card_counts.get(node.id, 0)
        total_pyqs = pyq_counts.get(node.id, 0)
        total_resources = resource_counts.get(node.id, 0)
        mastered_weighted = mastery.get(node.id, 0.0) * card_counts.get(node.id, 0)

        for ch in child_nodes:
            ch_out, ch_cards, ch_mastered_weighted = _build(ch)
            built_children.append(ch_out)
            total_cards += ch_cards
            total_pyqs += ch_out.pyq_count
            total_resources += ch_out.resource_count
            mastered_weighted += ch_mastered_weighted

        node_mastery = (
            round(mastered_weighted / total_cards, 1) if total_cards > 0 else 0.0
        )
        out = SyllabusTreeNodeOut(
            id=node.id,
            parent_id=node.parent_id,
            level=node.level,
            title=node.title,
            title_local=node.title_local,
            order_index=node.order_index,
            weightage=node.weightage,
            est_hours=node.est_hours,
            priority=node.priority,
            is_skill_test=node.is_skill_test,
            paper_code=node.paper_code,
            card_count=total_cards,
            pyq_count=total_pyqs,
            resource_count=total_resources,
            mastery_pct=node_mastery,
            children=built_children,
        )
        return out, total_cards, mastered_weighted

    roots = sorted(children_map.get(None, []), key=lambda x: x.order_index)
    result: list[SyllabusTreeNodeOut] = []
    for r in roots:
        tree_node, _, _ = _build(r)
        result.append(tree_node)
    return result
