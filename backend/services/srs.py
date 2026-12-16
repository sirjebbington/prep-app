from __future__ import annotations

from collections import deque
from datetime import date, datetime, time, timezone
from typing import Any

from fsrs import Card as FsrsCard
from fsrs import Rating, Scheduler
from sqlalchemy import exists, func, select
from sqlalchemy.orm import Session

from backend.models import Card, Exam, Pyq, ReviewLog, StudyPlan, SyllabusNode
from backend.utils import get_app_tz, local_day_start_utc, now_utc, today_local

RATING_MAP: dict[int, Rating] = {
    1: Rating.Again,
    2: Rating.Hard,
    3: Rating.Good,
    4: Rating.Easy,
}

PRIORITY_RANK = {"very_high": 0, "high": 1, "moderate": 2}


def exam_date_for(db: Session, exam: Exam) -> date | None:
    plan = db.execute(
        select(StudyPlan)
        .where(StudyPlan.exam_id == exam.id, StudyPlan.is_active.is_(True))
        .order_by(StudyPlan.created_at.desc())
    ).scalars().first()
    if plan is not None:
        return plan.end_date
    raw = (exam.config_json or {}).get("exam_date")
    if isinstance(raw, str) and raw:
        try:
            return date.fromisoformat(raw)
        except ValueError:
            return None
    return None


def _ensure_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def review_card(
    db: Session,
    card_row: Card,
    rating: int,
    now: datetime | None = None,
    exam_date: date | None = None,
    confidence: str | None = None,
    is_correct: bool | None = None,
    time_taken_ms: int | None = None,
    client_review_id: str | None = None,
    desired_retention: float = 0.9,
) -> dict[str, Any]:
    if rating not in RATING_MAP:
        raise ValueError(f"Rating must be 1..4, got {rating}")

    review_dt = _ensure_utc(now or now_utc())
    had_prior_state = card_row.fsrs_state_json is not None
    fsrs_card = FsrsCard.from_dict(card_row.fsrs_state_json) if had_prior_state else FsrsCard()

    exam_cutoff: datetime | None = None
    cap = 36500
    if exam_date is not None:
        days_left = (exam_date - today_local(review_dt)).days
        if days_left > 0:
            cap = max(1, days_left)
            exam_cutoff = datetime.combine(exam_date, time.min, tzinfo=get_app_tz()).astimezone(
                timezone.utc
            )

    scheduler = Scheduler(
        desired_retention=float(desired_retention),
        maximum_interval=int(cap),
        enable_fuzzing=True,
    )
    updated_card, _fsrs_log = scheduler.review_card(
        fsrs_card,
        RATING_MAP[rating],
        review_datetime=review_dt,
    )

    due_dt = _ensure_utc(updated_card.due)
    if exam_cutoff is not None and due_dt > exam_cutoff:
        due_dt = exam_cutoff
        updated_card.due = exam_cutoff

    if rating == 1 and had_prior_state:
        card_row.lapses += 1
    card_row.is_leech = card_row.lapses >= 4

    state_dict = updated_card.to_dict()
    card_row.fsrs_state_json = state_dict
    card_row.due_at = due_dt

    log = ReviewLog(
        card_id=card_row.id,
        exam_id=card_row.exam_id,
        rating=rating,
        confidence=confidence,
        is_correct=is_correct,
        time_taken_ms=time_taken_ms,
        reviewed_at=review_dt,
        client_review_id=client_review_id,
    )
    db.add(log)
    db.flush()

    state_val = (
        int(updated_card.state.value)
        if hasattr(updated_card.state, "value")
        else int(updated_card.state)
    )
    interval_days = round(max(0.0, (due_dt - review_dt).total_seconds() / 86400.0), 2)
    return {
        "card_id": card_row.id,
        "due_at": due_dt,
        "state": state_val,
        "lapses": card_row.lapses,
        "is_leech": card_row.is_leech,
        "interval_days": interval_days,
    }


def _interleave_by_ratio(
    static_items: list[Card],
    ca_items: list[Card],
    ca_ratio: float,
) -> list[Card]:
    out: list[Card] = []
    s_q = deque(static_items)
    c_q = deque(ca_items)
    s_taken = 0
    c_taken = 0

    while s_q or c_q:
        if not s_q:
            out.append(c_q.popleft())
            c_taken += 1
            continue
        if not c_q:
            out.append(s_q.popleft())
            s_taken += 1
            continue

        total_so_far = s_taken + c_taken
        current_ca_share = c_taken / total_so_far if total_so_far > 0 else 0.0
        # Start with static cards, inject CA whenever CA lags behind target ratio
        if total_so_far > 0 and current_ca_share < ca_ratio:
            out.append(c_q.popleft())
            c_taken += 1
        else:
            out.append(s_q.popleft())
            s_taken += 1
    return out


def _balance_static_ca(
    due_list: list[Card],
    new_list: list[Card],
    limit: int,
    ca_ratio: float,
) -> list[Card]:
    due_ids = {c.id for c in due_list}
    static_pool = [c for c in due_list if not c.is_current_affairs] + [
        c for c in new_list if not c.is_current_affairs
    ]
    ca_pool = [c for c in due_list if c.is_current_affairs] + [
        c for c in new_list if c.is_current_affairs
    ]

    ca_target = round(limit * ca_ratio)
    static_target = max(0, limit - ca_target)

    picked_ca = ca_pool[:ca_target]
    picked_static = static_pool[:static_target]

    remaining_slots = limit - (len(picked_ca) + len(picked_static))
    if remaining_slots > 0 and len(picked_static) < len(static_pool):
        extra = static_pool[len(picked_static) : len(picked_static) + remaining_slots]
        picked_static.extend(extra)
        remaining_slots -= len(extra)
    if remaining_slots > 0 and len(picked_ca) < len(ca_pool):
        extra = ca_pool[len(picked_ca) : len(picked_ca) + remaining_slots]
        picked_ca.extend(extra)

    picked_due_static = [c for c in picked_static if c.id in due_ids]
    picked_due_ca = [c for c in picked_ca if c.id in due_ids]
    picked_new_static = [c for c in picked_static if c.id not in due_ids]
    picked_new_ca = [c for c in picked_ca if c.id not in due_ids]

    return _interleave_by_ratio(picked_due_static, picked_due_ca, ca_ratio) + _interleave_by_ratio(
        picked_new_static, picked_new_ca, ca_ratio
    )


def _descendant_topic_ids(nodes: list[SyllabusNode], root_id: str) -> set[str]:
    children_map: dict[str | None, list[SyllabusNode]] = {}
    for n in nodes:
        children_map.setdefault(n.parent_id, []).append(n)
    found: set[str] = set()
    stack = [root_id]
    while stack:
        cur = stack.pop()
        found.add(cur)
        for ch in children_map.get(cur, []):
            if ch.id not in found:
                stack.append(ch.id)
    return found


def _cutoff_event_month(local_today: date, months: int) -> str:
    total = local_today.year * 12 + (local_today.month - 1) - max(0, months)
    year = total // 12
    month = (total % 12) + 1
    return f"{year:04d}-{month:02d}"


def build_queue(
    db: Session,
    exam: Exam,
    now: datetime | None = None,
    mode: str | None = None,
    paper: str | None = None,
    subject: str | None = None,
    topic: str | None = None,
    ca_months: int | None = None,
    pyq_only: bool = False,
    leech: bool = False,
    bookmarked: bool = False,
    new_cap: int | None = None,
    limit: int = 100,
) -> dict[str, Any]:
    ref_now = _ensure_utc(now or now_utc())
    effective_mode = mode if mode is not None else ("all" if leech else "due")

    srs_cfg = (exam.config_json or {}).get("srs") or {}
    ca_ratio = float(srs_cfg.get("ca_ratio", 0.4))
    effective_new_cap = (
        int(new_cap) if new_cap is not None else int(srs_cfg.get("new_cards_per_day", 20))
    )

    nodes = db.execute(select(SyllabusNode).where(SyllabusNode.exam_id == exam.id)).scalars().all()
    nodes_by_id = {n.id: n for n in nodes}

    def _norm_node(raw: str) -> str:
        prefix = f"{exam.id}:"
        return raw if raw.startswith(prefix) else f"{prefix}{raw}"

    allowed_topic_ids: set[str] | None = None
    if topic:
        t_full = _norm_node(topic)
        allowed_topic_ids = _descendant_topic_ids(nodes, t_full)
    elif subject:
        s_full = _norm_node(subject)
        allowed_topic_ids = _descendant_topic_ids(nodes, s_full)
    elif paper:
        allowed_topic_ids = {n.id for n in nodes if n.paper_code == paper}
        if not allowed_topic_ids:
            p_full = _norm_node(paper)
            allowed_topic_ids = _descendant_topic_ids(nodes, p_full)

    stmt = select(Card).where(Card.exam_id == exam.id, Card.status == "published")
    if allowed_topic_ids is not None:
        if not allowed_topic_ids:
            return {
                "cards": [],
                "counts": {
                    "due": 0,
                    "new_available": 0,
                    "new_cap_remaining": effective_new_cap,
                    "leeches": 0,
                },
            }
        stmt = stmt.where(Card.topic_id.in_(allowed_topic_ids))

    if ca_months is not None:
        cutoff_ym = _cutoff_event_month(today_local(ref_now), int(ca_months))
        stmt = stmt.where(
            Card.is_current_affairs.is_(True),
            Card.event_month.is_not(None),
            Card.event_month >= cutoff_ym,
        )

    if pyq_only:
        stmt = stmt.where(exists().where(Pyq.converted_card_id == Card.id))

    if leech:
        stmt = stmt.where(Card.is_leech.is_(True))

    matching = list(db.execute(stmt).scalars().all())
    if bookmarked:
        matching = [c for c in matching if "bookmarked" in (c.tags_json or [])]

    day_start = local_day_start_utc(today_local(ref_now))
    first_rev_subq = (
        select(ReviewLog.card_id, func.min(ReviewLog.reviewed_at).label("first_rev"))
        .where(ReviewLog.exam_id == exam.id)
        .group_by(ReviewLog.card_id)
        .subquery()
    )
    new_introduced_today = int(
        db.execute(
            select(func.count())
            .select_from(first_rev_subq)
            .where(first_rev_subq.c.first_rev >= day_start)
        ).scalar_one()
    )
    new_cap_remaining = max(0, effective_new_cap - new_introduced_today)

    due_cards = sorted(
        [c for c in matching if c.fsrs_state_json is not None and c.due_at is not None and _ensure_utc(c.due_at) <= ref_now],
        key=lambda c: _ensure_utc(c.due_at),  # type: ignore[arg-type]
    )
    new_cards = sorted(
        [c for c in matching if c.fsrs_state_json is None],
        key=lambda c: (
            PRIORITY_RANK.get(
                nodes_by_id[c.topic_id].priority if c.topic_id in nodes_by_id else "moderate", 2
            ),
            _ensure_utc(c.created_at),
        ),
    )
    leeches_count = sum(1 for c in matching if c.is_leech)

    if effective_mode == "due":
        eligible_new = new_cards[:new_cap_remaining]
        if ca_months is None:
            selected = _balance_static_ca(due_cards, eligible_new, limit=limit, ca_ratio=ca_ratio)
        else:
            selected = (due_cards + eligible_new)[:limit]
    else:
        selected = sorted(
            matching,
            key=lambda c: (
                c.due_at is None,
                _ensure_utc(c.due_at) if c.due_at is not None else ref_now,
                _ensure_utc(c.created_at),
            ),
        )[:limit]

    return {
        "cards": [serialize_card(c, nodes_by_id.get(c.topic_id)) for c in selected],
        "counts": {
            "due": len(due_cards),
            "new_available": len(new_cards),
            "new_cap_remaining": new_cap_remaining,
            "leeches": leeches_count,
        },
    }


def serialize_card(card: Card, topic: SyllabusNode | None = None) -> dict[str, Any]:
    return {
        "id": card.id,
        "card_type": card.card_type,
        "front": card.front,
        "back": card.back,
        "options": card.options_json,
        "correct_option_index": card.correct_option_index,
        "explanation": card.explanation,
        "mnemonic_note": card.mnemonic_note,
        "is_current_affairs": card.is_current_affairs,
        "event_month": card.event_month,
        "source_url": card.source_url,
        "source_ref": card.source_ref,
        "topic_id": card.topic_id,
        "topic_title": topic.title if topic else "",
        "paper_code": topic.paper_code if topic else None,
        "tags": list(card.tags_json or []),
        "status": card.status,
        "due_at": card.due_at,
        "lapses": card.lapses,
        "is_leech": card.is_leech,
        "is_new": card.fsrs_state_json is None,
    }
