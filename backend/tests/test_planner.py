from __future__ import annotations

from collections import defaultdict
from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.models import Exam, StudyPlanDay, SyllabusNode
from backend.services.planner import build_days, create_plan, rebalance


def _load_topics(db: Session) -> list[dict]:
    nodes = (
        db.execute(
            select(SyllabusNode)
            .where(SyllabusNode.exam_id == "opsc-aso", SyllabusNode.level == "topic")
            .order_by(SyllabusNode.paper_code, SyllabusNode.order_index)
        )
        .scalars()
        .all()
    )
    return [
        {
            "id": n.id,
            "title": n.title,
            "paper_code": n.paper_code,
            "est_hours": n.est_hours,
            "weightage": n.weightage,
            "priority": n.priority,
            "is_skill_test": n.is_skill_test,
            "order_index": n.order_index,
        }
        for n in nodes
    ]


def test_build_days_structure_and_paper_shares(db: Session) -> None:
    topics = _load_topics(db)
    start = date(2026, 1, 5)  # Monday
    end = start + timedelta(days=89)  # 90-day plan
    days = build_days(
        topics=topics,
        start=start,
        end=end,
        weekday_hours=4.0,
        weekend_hours=6.0,
        rest_day=5,  # Saturday rest day
        revision_buffer_pct=22,
        daily_review_pct=25,
    )

    assert len(days) == 90
    rev_days = [d for d in days if d["phase"] == "revision"]
    expected_rev = round(90 * 0.22)
    assert abs(len(rev_days) - expected_rev) <= 1

    # Rest days have 0 minutes and no tasks
    for d in days:
        if d["plan_date"].weekday() == 5:
            assert d["planned_minutes"] == 0
            assert d["tasks"] == []

    # Daily reserve on foundation/practice weekdays (4h = 240m -> 25% = 60m ± 5m)
    weekday_found = next(
        d for d in days if d["phase"] == "foundation" and d["plan_date"].weekday() == 0
    )
    reserve_mins = sum(
        t["minutes"]
        for t in weekday_found["tasks"]
        if t["type"] in ("srs_review", "current_affairs")
    )
    assert abs(reserve_mins - 60) <= 5

    # Every topic appears and each written paper gets >= 20% of topic minutes
    topic_mins: dict[str, int] = defaultdict(int)
    paper_mins: dict[str, int] = defaultdict(int)
    for d in days:
        for t in d["tasks"]:
            if t["type"] in ("topic_study", "skill_practice"):
                topic_mins[t["topic_id"]] += t["minutes"]
                paper_mins[t["paper_code"]] += t["minutes"]

    all_topic_ids = {t["id"] for t in topics}
    assert set(topic_mins.keys()) == all_topic_ids

    total_topic_mins = sum(paper_mins.values())
    for p in ("paper_1", "paper_2", "paper_3"):
        assert paper_mins[p] / total_topic_mins >= 0.195


def test_rebalance_preserves_past_and_conserves_remaining_minutes(db: Session) -> None:
    exam = db.get(Exam, "opsc-aso")
    assert exam is not None
    start = date(2026, 2, 2)  # Monday
    end = start + timedelta(days=89)  # 90-day plan
    plan, days = create_plan(
        db,
        exam,
        {
            "start_date": start,
            "end_date": end,
            "weekday_hours": 4.0,
            "weekend_hours": 6.0,
            "rest_day": None,
        },
    )

    today = start + timedelta(days=10)
    # Mark day 0 completely done, day 1 partially done, days 2..9 untouched (missed)
    day0, day1 = days[0], days[1]
    day0.completed_task_ids_json = [t["id"] for t in day0.tasks_json]
    day0.actual_minutes_logged = day0.planned_minutes
    day0.notes = "Finished strong"

    day1.completed_task_ids_json = [day1.tasks_json[0]["id"]]
    day1.actual_minutes_logged = day1.tasks_json[0]["minutes"]
    day1.notes = "Partial day"
    db.commit()

    # Snapshot past rows and expected remaining topic minutes before rebalance
    past_snapshots = {}
    expected_remaining: dict[str, int] = defaultdict(int)
    for d in days:
        if d.plan_date < today:
            past_snapshots[d.id] = (
                list(d.tasks_json),
                list(d.completed_task_ids_json),
                d.actual_minutes_logged,
                d.notes,
            )
            done_set = set(d.completed_task_ids_json)
            for t in d.tasks_json:
                if t["type"] in ("topic_study", "skill_practice") and t["id"] not in done_set:
                    expected_remaining[t["topic_id"]] += t["minutes"]
        else:
            for t in d.tasks_json:
                if t["type"] in ("topic_study", "skill_practice"):
                    expected_remaining[t["topic_id"]] += t["minutes"]

    summary = rebalance(db, plan, today=today)
    assert summary["preserved_days"] == 10
    assert summary["rebuilt_days"] == 80
    assert summary["compressed"] is False

    refreshed = (
        db.execute(
            select(StudyPlanDay)
            .where(StudyPlanDay.plan_id == plan.id)
            .order_by(StudyPlanDay.plan_date.asc())
        )
        .scalars()
        .all()
    )

    # Past rows untouched except status
    for d in refreshed:
        if d.plan_date < today:
            assert (
                list(d.tasks_json),
                list(d.completed_task_ids_json),
                d.actual_minutes_logged,
                d.notes,
            ) == past_snapshots[d.id]

    assert refreshed[0].status == "done"
    assert refreshed[1].status == "partial"
    assert refreshed[2].status == "missed"

    # Remaining topic minutes conserved within ±5 min per topic
    actual_future_by_topic: dict[str, int] = defaultdict(int)
    for d in refreshed:
        if d.plan_date >= today:
            for t in d.tasks_json:
                if t["type"] in ("topic_study", "skill_practice"):
                    actual_future_by_topic[t["topic_id"]] += t["minutes"]

    for tid, exp_mins in expected_remaining.items():
        assert abs(actual_future_by_topic.get(tid, 0) - exp_mins) <= 5
