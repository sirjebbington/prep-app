from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.db import get_db
from backend.models import Card, Exam, ReviewLog
from backend.routers.exams import get_active_exam
from backend.schemas import BatchReviewIn, BatchReviewOut, CardQueueOut, ReviewIn, ReviewOut
from backend.security import require_user
from backend.services.srs import build_queue, exam_date_for, review_card
from backend.utils import now_utc

router = APIRouter(prefix="/cards", tags=["cards"])


def _ensure_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


@router.get("/queue", response_model=CardQueueOut)
def get_card_queue(
    mode: Optional[str] = Query(default=None, pattern="^(due|all)$"),
    paper: Optional[str] = None,
    subject: Optional[str] = None,
    topic: Optional[str] = None,
    ca_months: Optional[int] = Query(default=None, ge=1, le=60),
    pyq_only: bool = False,
    leech: bool = False,
    bookmarked: bool = False,
    new_cap: Optional[int] = Query(default=None, ge=0, le=500),
    limit: int = Query(default=100, ge=1, le=1000),
    _role: str = Depends(require_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    exam = get_active_exam(db)
    return build_queue(
        db=db,
        exam=exam,
        now=now_utc(),
        mode=mode,
        paper=paper,
        subject=subject,
        topic=topic,
        ca_months=ca_months,
        pyq_only=pyq_only,
        leech=leech,
        bookmarked=bookmarked,
        new_cap=new_cap,
        limit=limit,
    )


@router.post("/{card_id}/review", response_model=ReviewOut)
def post_card_review(
    card_id: str,
    payload: ReviewIn,
    _role: str = Depends(require_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    card = db.get(Card, card_id)
    if card is None:
        raise HTTPException(status_code=404, detail="Card not found")

    if payload.client_review_id:
        existing_log = db.execute(
            select(ReviewLog).where(ReviewLog.client_review_id == payload.client_review_id)
        ).scalars().first()
        if existing_log is not None:
            st = card.fsrs_state_json or {}
            due = card.due_at or now_utc()
            return {
                "card_id": card.id,
                "due_at": due,
                "state": int(st.get("state", 1)),
                "lapses": card.lapses,
                "is_leech": card.is_leech,
                "interval_days": 0.0,
            }

    exam = db.get(Exam, card.exam_id) or get_active_exam(db)
    ex_date = exam_date_for(db, exam)
    desired_ret = float(((exam.config_json or {}).get("srs") or {}).get("desired_retention", 0.9))

    res = review_card(
        db=db,
        card_row=card,
        rating=payload.rating,
        now=payload.reviewed_at or now_utc(),
        exam_date=ex_date,
        confidence=payload.confidence,
        is_correct=payload.is_correct,
        time_taken_ms=payload.time_taken_ms,
        client_review_id=payload.client_review_id,
        desired_retention=desired_ret,
    )
    db.commit()
    return res


@router.post("/reviews/batch", response_model=BatchReviewOut)
def post_reviews_batch(
    payload: BatchReviewIn,
    _role: str = Depends(require_user),
    db: Session = Depends(get_db),
) -> BatchReviewOut:
    exam = get_active_exam(db)
    ex_date = exam_date_for(db, exam)
    desired_ret = float(((exam.config_json or {}).get("srs") or {}).get("desired_retention", 0.9))

    items = sorted(
        payload.reviews,
        key=lambda r: _ensure_utc(r.reviewed_at) if r.reviewed_at else now_utc(),
    )

    applied = 0
    skipped = 0
    seen_ids: set[str] = set()

    for item in items:
        if item.client_review_id:
            if item.client_review_id in seen_ids:
                skipped += 1
                continue
            exists = db.execute(
                select(ReviewLog.id).where(ReviewLog.client_review_id == item.client_review_id)
            ).scalar_one_or_none()
            if exists is not None:
                skipped += 1
                continue
            seen_ids.add(item.client_review_id)

        card = db.get(Card, item.card_id)
        if card is None:
            skipped += 1
            continue

        last_rev = db.execute(
            select(func.max(ReviewLog.reviewed_at)).where(ReviewLog.card_id == card.id)
        ).scalar_one_or_none()
        rev_dt = _ensure_utc(item.reviewed_at) if item.reviewed_at else now_utc()
        if last_rev is not None:
            last_utc = _ensure_utc(last_rev)
            if rev_dt < last_utc:
                rev_dt = last_utc

        card_exam = db.get(Exam, card.exam_id) or exam
        c_exam_date = exam_date_for(db, card_exam) if card_exam.id != exam.id else ex_date

        review_card(
            db=db,
            card_row=card,
            rating=item.rating,
            now=rev_dt,
            exam_date=c_exam_date,
            confidence=item.confidence,
            is_correct=item.is_correct,
            time_taken_ms=item.time_taken_ms,
            client_review_id=item.client_review_id,
            desired_retention=desired_ret,
        )
        applied += 1

    db.commit()
    return BatchReviewOut(applied=applied, skipped=skipped)


@router.post("/{card_id}/bookmark")
def toggle_card_bookmark(
    card_id: str,
    _role: str = Depends(require_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    card = db.get(Card, card_id)
    if card is None:
        raise HTTPException(status_code=404, detail="Card not found")

    tags = list(card.tags_json or [])
    if "bookmarked" in tags:
        tags = [t for t in tags if t != "bookmarked"]
        is_bm = False
    else:
        tags = [*tags, "bookmarked"]
        is_bm = True

    card.tags_json = tags
    db.commit()
    return {"card_id": card.id, "bookmarked": is_bm, "tags": tags}
