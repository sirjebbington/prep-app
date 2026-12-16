from __future__ import annotations

from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.models import Card, Exam, MockAttempt, ReviewLog, StudyPlan, StudyPlanDay, SyllabusNode
from backend.services.srs import exam_date_for
from backend.utils import get_app_tz, local_day_start_utc, now_utc, today_local


def _ensure_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _compute_streak(active_dates: set[date], today: date) -> int:
    if not active_dates:
        return 0
    cursor = today if today in active_dates else (today - timedelta(days=1))
    streak = 0
    while cursor in active_dates:
        streak += 1
        cursor -= timedelta(days=1)
    return streak


def confidence_stats(db: Session, exam: Exam) -> dict[str, Any]:
    logs = (
        db.execute(
            select(ReviewLog).where(
                ReviewLog.exam_id == exam.id,
                ReviewLog.confidence.is_not(None),
            )
        )
        .scalars()
        .all()
    )
    nm = float(exam.negative_marking)
    buckets: dict[str, dict[str, Any]] = {}
    for key in ("sure", "fifty_fifty", "guess", "skip"):
        buckets[key] = {
            "confidence": key,
            "attempts": 0,
            "correct": 0,
            "wrong": 0,
            "net": 0.0,
            "net_per_attempt": 0.0,
            "accuracy_pct": 0.0,
        }

    for log in logs:
        key = str(log.confidence)
        if key not in buckets:
            continue
        b = buckets[key]
        b["attempts"] += 1
        if key == "skip" or log.is_correct is None:
            continue
        if log.is_correct:
            b["correct"] += 1
        else:
            b["wrong"] += 1

    for key, b in buckets.items():
        if key == "skip":
            b["net"] = 0.0
            b["net_per_attempt"] = 0.0
            b["accuracy_pct"] = 0.0
        else:
            net = round(b["correct"] - nm * b["wrong"], 2)
            b["net"] = net
            b["net_per_attempt"] = round(net / b["attempts"], 3) if b["attempts"] > 0 else 0.0
            b["accuracy_pct"] = round((b["correct"] / b["attempts"]) * 100.0, 1) if b["attempts"] > 0 else 0.0

    ff = buckets["fifty_fifty"]
    if ff["attempts"] < 5:
        verdict = "insufficient"
    elif ff["net"] >= 0:
        verdict = "positive"
    else:
        verdict = "negative"

    return {
        "negative_marking": nm,
        "buckets": list(buckets.values()),
        "fifty_fifty_verdict": verdict,
    }


def topic_mastery_map(cards: list[Card]) -> dict[str, float]:
    totals: dict[str, int] = defaultdict(int)
    mastered: dict[str, int] = defaultdict(int)
    for c in cards:
        if c.status != "published":
            continue
        totals[c.topic_id] += 1
        st = c.fsrs_state_json
        if isinstance(st, dict):
            state = st.get("state")
            stability = st.get("stability") or 0.0
            if state == 2 and float(stability) >= 7.0:
                mastered[c.topic_id] += 1
    return {
        tid: round((mastered[tid] / tot) * 100.0, 1) if tot > 0 else 0.0
        for tid, tot in totals.items()
    }


def dashboard_stats(db: Session, exam: Exam, now: datetime | None = None) -> dict[str, Any]:
    ref_now = _ensure_utc(now or now_utc())
    tz = get_app_tz()
    today = today_local(ref_now)
    day_start = local_day_start_utc(today)

    ex_date = exam_date_for(db, exam)
    days_left = (ex_date - today).days if ex_date is not None else None

    cards = list(
        db.execute(select(Card).where(Card.exam_id == exam.id, Card.status == "published"))
        .scalars()
        .all()
    )
    nodes = list(
        db.execute(select(SyllabusNode).where(SyllabusNode.exam_id == exam.id)).scalars().all()
    )
    nodes_by_id = {n.id: n for n in nodes}

    due_now = sum(
        1
        for c in cards
        if c.fsrs_state_json is not None and c.due_at is not None and _ensure_utc(c.due_at) <= ref_now
    )
    new_available = sum(1 for c in cards if c.fsrs_state_json is None)
    leeches_list = sorted(
        [c for c in cards if c.is_leech],
        key=lambda c: (-c.lapses, c.created_at),
    )

    logs = list(
        db.execute(select(ReviewLog).where(ReviewLog.exam_id == exam.id)).scalars().all()
    )
    reviews_today = sum(1 for l in logs if _ensure_utc(l.reviewed_at) >= day_start)

    active_dates: set[date] = set()
    reviews_by_day: dict[date, int] = defaultdict(int)
    for l in logs:
        ld = _ensure_utc(l.reviewed_at).astimezone(tz).date()
        active_dates.add(ld)
        reviews_by_day[ld] += 1

    active_plan = (
        db.execute(
            select(StudyPlan)
            .where(StudyPlan.exam_id == exam.id, StudyPlan.is_active.is_(True))
            .order_by(StudyPlan.created_at.desc())
        )
        .scalars()
        .first()
    )
    plan_days: list[StudyPlanDay] = []
    today_plan_summary: dict[str, Any] | None = None
    if active_plan is not None:
        plan_days = list(
            db.execute(select(StudyPlanDay).where(StudyPlanDay.plan_id == active_plan.id))
            .scalars()
            .all()
        )
        for pd in plan_days:
            if pd.actual_minutes_logged > 0 or bool(pd.completed_task_ids_json):
                active_dates.add(pd.plan_date)
            if pd.plan_date == today:
                tasks = list(pd.tasks_json or [])
                done_ids = set(pd.completed_task_ids_json or [])
                today_plan_summary = {
                    "plan_date": pd.plan_date.isoformat(),
                    "phase": pd.phase,
                    "planned_minutes": pd.planned_minutes,
                    "actual_minutes_logged": pd.actual_minutes_logged,
                    "tasks_total": len(tasks),
                    "tasks_completed": sum(1 for t in tasks if str(t.get("id")) in done_ids),
                    "status": pd.status,
                }

    streak = _compute_streak(active_dates, today)

    # Paper coverage
    paper_meta = {
        str(p["code"]): str(p["title"])
        for p in (exam.config_json or {}).get("papers") or []
        if p.get("code")
    }
    paper_coverage: list[dict[str, Any]] = []
    if plan_days:
        planned_by_paper: dict[str, int] = defaultdict(int)
        done_by_paper: dict[str, int] = defaultdict(int)
        for pd in plan_days:
            done_ids = set(pd.completed_task_ids_json or [])
            for t in pd.tasks_json or []:
                if t.get("type") in ("topic_study", "skill_practice") and t.get("paper_code"):
                    pcode = str(t["paper_code"])
                    mins = int(t.get("minutes", 0))
                    planned_by_paper[pcode] += mins
                    if str(t.get("id")) in done_ids:
                        done_by_paper[pcode] += mins
        for pcode, title in paper_meta.items():
            tot = planned_by_paper.get(pcode, 0)
            done = done_by_paper.get(pcode, 0)
            pct = round((done / tot) * 100.0, 1) if tot > 0 else 0.0
            paper_coverage.append(
                {
                    "paper_code": pcode,
                    "title": title,
                    "coverage_pct": pct,
                    "completed_minutes": done,
                    "planned_minutes": tot,
                }
            )
    else:
        reviewed_topic_ids = {c.topic_id for c in cards if c.fsrs_state_json is not None}
        topics_by_paper: dict[str, list[str]] = defaultdict(list)
        for n in nodes:
            if n.level == "topic" and n.paper_code:
                topics_by_paper[n.paper_code].append(n.id)
        for pcode, title in paper_meta.items():
            tids = topics_by_paper.get(pcode, [])
            covered = sum(1 for tid in tids if tid in reviewed_topic_ids)
            pct = round((covered / len(tids)) * 100.0, 1) if tids else 0.0
            paper_coverage.append(
                {
                    "paper_code": pcode,
                    "title": title,
                    "coverage_pct": pct,
                    "completed_minutes": 0,
                    "planned_minutes": 0,
                }
            )

    # Last 14 days review activity
    reviews_14d = []
    for offset in range(13, -1, -1):
        d = today - timedelta(days=offset)
        reviews_14d.append({"date": d.isoformat(), "count": reviews_by_day.get(d, 0)})

    # Last 5 mocks
    recent_mocks = list(
        db.execute(
            select(MockAttempt)
            .where(MockAttempt.exam_id == exam.id)
            .order_by(MockAttempt.created_at.desc())
            .limit(5)
        )
        .scalars()
        .all()
    )

    return {
        "exam_id": exam.id,
        "exam_name": exam.name,
        "exam_date": ex_date.isoformat() if ex_date else None,
        "days_left": days_left,
        "streak_days": streak,
        "today_plan": today_plan_summary,
        "cards": {
            "due_now": due_now,
            "new_available": new_available,
            "total_published": len(cards),
            "leeches": len(leeches_list),
            "reviews_today": reviews_today,
        },
        "paper_coverage": paper_coverage,
        "confidence": confidence_stats(db, exam),
        "recent_mocks": [
            {
                "id": m.id,
                "mode": m.mode,
                "paper_code": m.paper_code,
                "year": m.year,
                "total_questions": m.total_questions,
                "correct": m.correct,
                "wrong": m.wrong,
                "skipped": m.skipped,
                "net_score": m.net_score,
                "created_at": m.created_at.isoformat(),
            }
            for m in recent_mocks
        ],
        "reviews_14d": reviews_14d,
        "top_leeches": [
            {
                "id": c.id,
                "front": c.front[:140],
                "lapses": c.lapses,
                "topic_id": c.topic_id,
                "topic_title": nodes_by_id[c.topic_id].title if c.topic_id in nodes_by_id else "",
            }
            for c in leeches_list[:5]
        ],
    }
