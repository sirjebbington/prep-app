from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.db import get_db
from backend.models import Card, Exam, MockAttempt, Pyq, SourceProfile, SyllabusNode
from backend.routers.exams import get_active_exam
from backend.schemas import (
    AdminCardPatchIn,
    AdminPyqImportIn,
    BulkCardsActionIn,
    CardOut,
    ExamSummaryOut,
    SourceProfileIn,
    SourceProfilePatchIn,
)
from backend.security import require_admin
from backend.seed import load_seed
from backend.services.pyq_import import import_pyqs, parse_csv, parse_json
from backend.services.srs import serialize_card
from backend.utils import content_hash

router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[Depends(require_admin)])


@router.get("/inventory")
def get_inventory(db: Session = Depends(get_db)) -> dict[str, Any]:
    exam = get_active_exam(db)
    status_rows = db.execute(
        select(Card.status, func.count())
        .where(Card.exam_id == exam.id)
        .group_by(Card.status)
    ).all()
    cards_by_status = {str(st): int(cnt) for st, cnt in status_rows}
    pyqs_count = int(
        db.execute(select(func.count()).select_from(Pyq).where(Pyq.exam_id == exam.id)).scalar_one()
    )
    mocks_count = int(
        db.execute(
            select(func.count()).select_from(MockAttempt).where(MockAttempt.exam_id == exam.id)
        ).scalar_one()
    )
    sources_count = int(
        db.execute(
            select(func.count())
            .select_from(SourceProfile)
            .where(SourceProfile.exam_id == exam.id, SourceProfile.enabled.is_(True))
        ).scalar_one()
    )
    topics_count = int(
        db.execute(
            select(func.count())
            .select_from(SyllabusNode)
            .where(SyllabusNode.exam_id == exam.id, SyllabusNode.level == "topic")
        ).scalar_one()
    )
    return {
        "exam_id": exam.id,
        "exam_name": exam.name,
        "cards": {
            "published": cards_by_status.get("published", 0),
            "pending_review": cards_by_status.get("pending_review", 0),
            "archived": cards_by_status.get("archived", 0),
            "total": sum(cards_by_status.values()),
        },
        "pyqs": pyqs_count,
        "mocks": mocks_count,
        "enabled_sources": sources_count,
        "topics": topics_count,
    }


@router.get("/inbox", response_model=list[CardOut])
def get_inbox(
    status: str = Query(default="pending_review", pattern="^(pending_review|published|archived)$"),
    limit: int = Query(default=500, ge=1, le=2000),
    db: Session = Depends(get_db),
) -> list[dict[str, Any]]:
    exam = get_active_exam(db)
    nodes = {
        n.id: n
        for n in db.execute(select(SyllabusNode).where(SyllabusNode.exam_id == exam.id))
        .scalars()
        .all()
    }
    cards = (
        db.execute(
            select(Card)
            .where(Card.exam_id == exam.id, Card.status == status)
            .order_by(Card.created_at.desc())
            .limit(limit)
        )
        .scalars()
        .all()
    )
    return [serialize_card(c, nodes.get(c.topic_id)) for c in cards]


@router.post("/cards/bulk")
def bulk_update_cards(
    payload: BulkCardsActionIn,
    db: Session = Depends(get_db),
) -> dict[str, int]:
    if not payload.ids:
        return {"updated": 0}
    target_status = "published" if payload.action == "approve" else "archived"
    rows = db.execute(select(Card).where(Card.id.in_(payload.ids))).scalars().all()
    for row in rows:
        row.status = target_status
    db.commit()
    return {"updated": len(rows)}


@router.patch("/cards/{card_id}", response_model=CardOut)
def patch_admin_card(
    card_id: str,
    payload: AdminCardPatchIn,
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    card = db.get(Card, card_id)
    if card is None:
        raise HTTPException(status_code=404, detail="Card not found")

    if payload.topic_id is not None:
        prefix = f"{card.exam_id}:"
        tid = payload.topic_id if payload.topic_id.startswith(prefix) else f"{prefix}{payload.topic_id}"
        node = db.get(SyllabusNode, tid)
        if node is None or node.exam_id != card.exam_id:
            raise HTTPException(status_code=400, detail=f"Invalid topic_id: {payload.topic_id}")
        card.topic_id = tid
    if payload.card_type is not None:
        card.card_type = payload.card_type
    if payload.front is not None:
        card.front = payload.front
    if payload.back is not None:
        card.back = payload.back
    if payload.options is not None:
        card.options_json = list(payload.options)
    if payload.correct_option_index is not None:
        card.correct_option_index = payload.correct_option_index
    if payload.explanation is not None:
        card.explanation = payload.explanation
    if payload.mnemonic_note is not None:
        card.mnemonic_note = payload.mnemonic_note
    if payload.is_current_affairs is not None:
        card.is_current_affairs = payload.is_current_affairs
    if payload.event_month is not None:
        card.event_month = payload.event_month or None
    if payload.source_url is not None:
        card.source_url = payload.source_url or None
    if payload.tags is not None:
        card.tags_json = list(payload.tags)
    if payload.status is not None:
        card.status = payload.status

    new_hash = content_hash(card.card_type, card.front, card.back)
    conflict = db.execute(
        select(Card.id).where(
            Card.exam_id == card.exam_id,
            Card.content_hash == new_hash,
            Card.id != card.id,
        )
    ).scalar_one_or_none()
    if conflict is not None:
        db.rollback()
        raise HTTPException(status_code=409, detail="Another card with identical content already exists")

    card.content_hash = new_hash
    db.commit()
    db.refresh(card)
    topic = db.get(SyllabusNode, card.topic_id)
    return serialize_card(card, topic)


@router.post("/pyqs/import")
def admin_import_pyqs(
    payload: AdminPyqImportIn,
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    exam = get_active_exam(db)
    try:
        items = parse_json(payload.content) if payload.format == "json" else parse_csv(payload.content)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Failed to parse {payload.format}: {exc}") from exc
    return import_pyqs(db, exam.id, items, dry_run=payload.dry_run)


@router.get("/sources")
def list_sources(db: Session = Depends(get_db)) -> list[dict[str, Any]]:
    exam = get_active_exam(db)
    rows = (
        db.execute(
            select(SourceProfile)
            .where(SourceProfile.exam_id == exam.id)
            .order_by(SourceProfile.id.asc())
        )
        .scalars()
        .all()
    )
    return [
        {
            "id": r.id,
            "exam_id": r.exam_id,
            "name": r.name,
            "source_type": r.source_type,
            "url_or_query": r.url_or_query,
            "default_topic_id": r.default_topic_id,
            "is_current_affairs": r.is_current_affairs,
            "enabled": r.enabled,
        }
        for r in rows
    ]


@router.post("/sources")
def create_source(
    payload: SourceProfileIn,
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    exam = get_active_exam(db)
    existing = db.execute(
        select(SourceProfile).where(
            SourceProfile.exam_id == exam.id,
            SourceProfile.name == payload.name,
        )
    ).scalars().first()
    if existing is not None:
        raise HTTPException(status_code=409, detail="Source profile with this name already exists")

    topic_id = None
    if payload.default_topic_id:
        prefix = f"{exam.id}:"
        tid = (
            payload.default_topic_id
            if payload.default_topic_id.startswith(prefix)
            else f"{prefix}{payload.default_topic_id}"
        )
        if db.get(SyllabusNode, tid) is None:
            raise HTTPException(status_code=400, detail=f"Invalid default_topic_id: {payload.default_topic_id}")
        topic_id = tid

    row = SourceProfile(
        exam_id=exam.id,
        name=payload.name,
        source_type=payload.source_type,
        url_or_query=payload.url_or_query,
        default_topic_id=topic_id,
        is_current_affairs=payload.is_current_affairs,
        enabled=payload.enabled,
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return {
        "id": row.id,
        "exam_id": row.exam_id,
        "name": row.name,
        "source_type": row.source_type,
        "url_or_query": row.url_or_query,
        "default_topic_id": row.default_topic_id,
        "is_current_affairs": row.is_current_affairs,
        "enabled": row.enabled,
    }


@router.patch("/sources/{source_id}")
def patch_source(
    source_id: int,
    payload: SourceProfilePatchIn,
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    row = db.get(SourceProfile, source_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Source profile not found")

    if payload.name is not None:
        row.name = payload.name
    if payload.source_type is not None:
        row.source_type = payload.source_type
    if payload.url_or_query is not None:
        row.url_or_query = payload.url_or_query
    if payload.default_topic_id is not None:
        if payload.default_topic_id == "":
            row.default_topic_id = None
        else:
            prefix = f"{row.exam_id}:"
            tid = (
                payload.default_topic_id
                if payload.default_topic_id.startswith(prefix)
                else f"{prefix}{payload.default_topic_id}"
            )
            if db.get(SyllabusNode, tid) is None:
                raise HTTPException(status_code=400, detail="Invalid default_topic_id")
            row.default_topic_id = tid
    if payload.is_current_affairs is not None:
        row.is_current_affairs = payload.is_current_affairs
    if payload.enabled is not None:
        row.enabled = payload.enabled

    db.commit()
    db.refresh(row)
    return {
        "id": row.id,
        "exam_id": row.exam_id,
        "name": row.name,
        "source_type": row.source_type,
        "url_or_query": row.url_or_query,
        "default_topic_id": row.default_topic_id,
        "is_current_affairs": row.is_current_affairs,
        "enabled": row.enabled,
    }


@router.post("/exams/import")
def admin_import_exam(
    payload: dict[str, Any],
    db: Session = Depends(get_db),
) -> dict[str, int]:
    try:
        return load_seed(db, payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/exams/{exam_id}/activate", response_model=ExamSummaryOut)
def activate_exam(
    exam_id: str,
    db: Session = Depends(get_db),
) -> ExamSummaryOut:
    target = db.get(Exam, exam_id)
    if target is None:
        raise HTTPException(status_code=404, detail="Exam not found")

    all_exams = db.execute(select(Exam)).scalars().all()
    for ex in all_exams:
        ex.is_active = ex.id == exam_id
    db.commit()
    db.refresh(target)
    return ExamSummaryOut(
        id=target.id,
        name=target.name,
        code=target.code,
        is_active=target.is_active,
        negative_marking=target.negative_marking,
        total_written_marks=target.total_written_marks,
    )
