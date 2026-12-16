from __future__ import annotations

from collections import defaultdict, deque
from datetime import date, timedelta
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.models import Exam, StudyPlan, StudyPlanDay, SyllabusNode

PRIORITY_RANK = {"very_high": 0, "high": 1, "moderate": 2}
WRITTEN_PAPERS = ("paper_1", "paper_2", "paper_3")
DEFAULT_PAPER_DURATIONS = {"paper_1": 90, "paper_2": 90, "paper_3": 120}
DEFAULT_FOCUS_WEIGHTS = {"paper_1": 1.0, "paper_2": 1.0, "paper_3": 1.0, "paper_4": 0.6}


def _round5(val: float) -> int:
    return int(round(val / 5.0) * 5)


def _phase_for_index(idx: int, total_days: int, revision_buffer_pct: int) -> str:
    if total_days <= 1:
        return "foundation"
    rev_start = round(total_days * (1.0 - revision_buffer_pct / 100.0))
    rev_start = max(1, min(total_days, rev_start))
    found_end = round(rev_start * 0.70)
    if idx < found_end:
        return "foundation"
    if idx < rev_start:
        return "practice"
    return "revision"


def _compute_topic_targets(
    topics: list[dict[str, Any]],
    available_minutes: int,
    focus_weights: dict[str, float],
    min_written_share: float,
) -> dict[str, int]:
    if not topics or available_minutes <= 0:
        return {t["id"]: 0 for t in topics}

    weights: dict[str, float] = {}
    for t in topics:
        pcode = str(t.get("paper_code") or "paper_1")
        fw = float(focus_weights.get(pcode, 1.0))
        weights[t["id"]] = max(0.1, float(t["est_hours"]) * float(t["weightage"]) * fw)

    present_written = [
        p for p in WRITTEN_PAPERS if any(t.get("paper_code") == p for t in topics)
    ]
    if present_written and min_written_share > 0 and min_written_share * len(present_written) < 1.0:
        for _ in range(15):
            total_w = sum(weights.values())
            changed = False
            for p in present_written:
                p_ids = [t["id"] for t in topics if t.get("paper_code") == p]
                p_sum = sum(weights[tid] for tid in p_ids)
                if total_w > 0 and (p_sum / total_w) < min_written_share - 1e-6:
                    other_w = total_w - p_sum
                    target_pw = (min_written_share * other_w) / (1.0 - min_written_share)
                    scale = target_pw / max(p_sum, 1e-9)
                    for tid in p_ids:
                        weights[tid] *= scale
                    total_w = sum(weights.values())
                    changed = True
            if not changed:
                break

    total_w = sum(weights.values())
    min_per_topic = 15 if available_minutes >= 15 * len(topics) else (5 if available_minutes >= 5 * len(topics) else 0)
    targets: dict[str, int] = {}
    for t in topics:
        raw = available_minutes * (weights[t["id"]] / total_w)
        targets[t["id"]] = max(min_per_topic, _round5(raw))

    # Reconcile rounding difference with available_minutes so exact total matches
    diff = available_minutes - sum(targets.values())
    sorted_ids = sorted(targets.keys(), key=lambda tid: targets[tid], reverse=True)
    idx = 0
    guard = 0
    while abs(diff) >= 5 and sorted_ids and guard < 10000:
        tid = sorted_ids[idx % len(sorted_ids)]
        if diff > 0:
            targets[tid] += 5
            diff -= 5
        elif targets[tid] - 5 >= min_per_topic:
            targets[tid] -= 5
            diff += 5
        idx += 1
        guard += 1

    return targets


def _split_into_chunks(topic: dict[str, Any], total_minutes: int) -> list[dict[str, Any]]:
    chunks: list[dict[str, Any]] = []
    rem = int(total_minutes)
    while rem > 0:
        if rem <= 60:
            take = rem
        elif rem < 75:
            take = _round5(rem / 2.0)
            take = max(15, min(60, take))
        else:
            take = 60
        chunks.append(
            {
                "topic_id": topic["id"],
                "title": topic["title"],
                "paper_code": topic.get("paper_code"),
                "is_skill_test": bool(topic.get("is_skill_test", False)),
                "minutes": take,
            }
        )
        rem -= take
    return chunks


def _interleave_chunks(
    topics: list[dict[str, Any]],
    targets: dict[str, int],
) -> deque[dict[str, Any]]:
    paper_order: list[str] = []
    by_paper: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for t in topics:
        p = str(t.get("paper_code") or "paper_1")
        if p not in by_paper:
            paper_order.append(p)
        by_paper[p].append(t)

    paper_queues: dict[str, deque[dict[str, Any]]] = {}
    paper_totals: dict[str, int] = {}
    paper_alloc: dict[str, int] = {}

    for p in paper_order:
        ordered_topics = sorted(
            by_paper[p],
            key=lambda x: (PRIORITY_RANK.get(str(x.get("priority", "moderate")), 2), int(x.get("order_index", 0))),
        )
        q: deque[dict[str, Any]] = deque()
        tot = 0
        for t in ordered_topics:
            mins = int(targets.get(t["id"], 0))
            if mins > 0:
                for ch in _split_into_chunks(t, mins):
                    q.append(ch)
                    tot += ch["minutes"]
        if q:
            paper_queues[p] = q
            paper_totals[p] = tot
            paper_alloc[p] = 0

    interleaved: deque[dict[str, Any]] = deque()
    active_papers = [p for p in paper_order if p in paper_queues]
    while active_papers:
        best_p = min(
            active_papers,
            key=lambda p: (paper_alloc[p] / max(paper_totals[p], 1), paper_order.index(p)),
        )
        ch = paper_queues[best_p].popleft()
        interleaved.append(ch)
        paper_alloc[best_p] += ch["minutes"]
        if not paper_queues[best_p]:
            active_papers.remove(best_p)

    return interleaved


def _make_topic_task(chunk: dict[str, Any], minutes: int) -> dict[str, Any]:
    task_type = "skill_practice" if chunk["is_skill_test"] else "topic_study"
    prefix = "Practice (Computer): " if chunk["is_skill_test"] else "Study: "
    return {
        "type": task_type,
        "title": f"{prefix}{chunk['title']}",
        "minutes": minutes,
        "topic_id": chunk["topic_id"],
        "paper_code": chunk["paper_code"],
        "link": f"/guide#{chunk['topic_id']}",
    }


def _build_day_shells(
    dates: list[date],
    all_start: date,
    total_plan_days: int,
    weekday_hours: float,
    weekend_hours: float,
    rest_day: int | None,
    revision_buffer_pct: int,
    daily_review_pct: int,
    paper_durations: dict[str, int],
) -> list[dict[str, Any]]:
    shells: list[dict[str, Any]] = []
    mock_idx = 0
    rev_day_idx = 0

    for d in dates:
        day_idx = (d - all_start).days
        phase = _phase_for_index(day_idx, total_plan_days, revision_buffer_pct)
        is_rest = rest_day is not None and d.weekday() == rest_day
        if is_rest:
            shells.append(
                {
                    "plan_date": d,
                    "phase": phase,
                    "is_rest": True,
                    "srs_min": 0,
                    "ca_min": 0,
                    "mock_paper": None,
                    "mock_min": 0,
                    "topic_cap": 0,
                    "drill_min": 0,
                    "revision_cap": 0,
                    "notes": "Rest day",
                }
            )
            continue

        hours = weekend_hours if d.weekday() in (5, 6) else weekday_hours
        budget = _round5(hours * 60.0)
        rev_pct = 35 if phase == "revision" else daily_review_pct
        reserve = _round5(budget * rev_pct / 100.0)
        srs_min = _round5(reserve * 0.65)
        ca_min = max(0, reserve - srs_min)
        study = max(0, budget - (srs_min + ca_min))

        mock_paper: str | None = None
        mock_min = 0
        topic_cap = 0
        drill_min = 0
        revision_cap = 0

        if phase == "foundation":
            topic_cap = study
        elif phase == "practice":
            rem = study
            if d.weekday() == 6 and rem >= 60:
                mock_paper = WRITTEN_PAPERS[mock_idx % len(WRITTEN_PAPERS)]
                mock_idx += 1
                mock_min = min(rem, _round5(paper_durations.get(mock_paper, 90) + 20))
                rem -= mock_min
            topic_cap = _round5(rem * 0.70)
            drill_min = max(0, rem - topic_cap)
        else:
            rem = study
            if rev_day_idx % 2 == 1 and rem >= 60:
                mock_paper = WRITTEN_PAPERS[mock_idx % len(WRITTEN_PAPERS)]
                mock_idx += 1
                mock_min = min(rem, _round5(paper_durations.get(mock_paper, 90) + 20))
                rem -= mock_min
            rev_day_idx += 1
            revision_cap = rem

        shells.append(
            {
                "plan_date": d,
                "phase": phase,
                "is_rest": False,
                "srs_min": srs_min,
                "ca_min": ca_min,
                "mock_paper": mock_paper,
                "mock_min": mock_min,
                "topic_cap": topic_cap,
                "drill_min": drill_min,
                "revision_cap": revision_cap,
                "notes": "",
            }
        )
    return shells


def _populate_shells(
    shells: list[dict[str, Any]],
    topics: list[dict[str, Any]],
    chunk_queue: deque[dict[str, Any]],
    allow_revision_spill: bool = False,
    note_override: str = "",
) -> list[dict[str, Any]]:
    sorted_rev_topics = sorted(
        topics,
        key=lambda x: (PRIORITY_RANK.get(str(x.get("priority", "moderate")), 2), int(x.get("order_index", 0))),
    )
    rev_idx = 0
    first_fallback_topic = sorted_rev_topics[0] if sorted_rev_topics else None

    non_rest_learning_indices = [
        i for i, sh in enumerate(shells) if not sh["is_rest"] and sh["phase"] in ("foundation", "practice")
    ]
    last_learning_idx = non_rest_learning_indices[-1] if non_rest_learning_indices else -1

    results: list[dict[str, Any]] = []
    for i, sh in enumerate(shells):
        d: date = sh["plan_date"]
        if sh["is_rest"]:
            results.append(
                {
                    "plan_date": d,
                    "phase": sh["phase"],
                    "planned_minutes": 0,
                    "tasks": [],
                    "notes": sh["notes"],
                }
            )
            continue

        tasks: list[dict[str, Any]] = []
        if sh["srs_min"] > 0:
            tasks.append(
                {
                    "type": "srs_review",
                    "title": "FSRS Due Flashcards Review",
                    "minutes": sh["srs_min"],
                    "link": "/cards?mode=due",
                }
            )
        if sh["ca_min"] > 0:
            tasks.append(
                {
                    "type": "current_affairs",
                    "title": "Daily Current Affairs & News Cards",
                    "minutes": sh["ca_min"],
                    "link": "/cards?mode=due&ca_months=3",
                }
            )
        if sh["mock_paper"] and sh["mock_min"] > 0:
            p_label = sh["mock_paper"].replace("_", " ").title()
            tasks.append(
                {
                    "type": "full_mock",
                    "title": f"Timed Full Mock + Analysis ({p_label})",
                    "minutes": sh["mock_min"],
                    "paper_code": sh["mock_paper"],
                    "link": f"/pyqs/mock?paper={sh['mock_paper']}",
                }
            )

        first_topic_today: dict[str, Any] | None = None

        if sh["phase"] in ("foundation", "practice"):
            cap_left = sh["topic_cap"]
            min_split = 5 if i == last_learning_idx else 15
            while cap_left > 0 and chunk_queue:
                ch = chunk_queue[0]
                if ch["minutes"] <= cap_left:
                    chunk_queue.popleft()
                    tasks.append(_make_topic_task(ch, ch["minutes"]))
                    if first_topic_today is None:
                        first_topic_today = ch
                    cap_left -= ch["minutes"]
                elif cap_left >= min_split:
                    tasks.append(_make_topic_task(ch, cap_left))
                    if first_topic_today is None:
                        first_topic_today = ch
                    ch["minutes"] -= cap_left
                    cap_left = 0
                else:
                    break

            # Fill leftover learning capacity with revision if topic chunks finished early
            while cap_left >= 15 and sorted_rev_topics:
                rt = sorted_rev_topics[rev_idx % len(sorted_rev_topics)]
                rev_idx += 1
                block = min(30, cap_left)
                tasks.append(
                    {
                        "type": "revision",
                        "title": f"Revise: {rt['title']}",
                        "minutes": block,
                        "topic_id": rt["id"],
                        "paper_code": rt.get("paper_code"),
                        "link": f"/guide#{rt['id']}",
                    }
                )
                cap_left -= block

            if sh["drill_min"] > 0:
                ref_t = first_topic_today or (
                    {
                        "topic_id": first_fallback_topic["id"],
                        "title": first_fallback_topic["title"],
                        "paper_code": first_fallback_topic.get("paper_code"),
                    }
                    if first_fallback_topic
                    else None
                )
                tasks.append(
                    {
                        "type": "pyq_drill",
                        "title": f"Topic PYQ Drill{': ' + ref_t['title'] if ref_t else ''}",
                        "minutes": sh["drill_min"],
                        "topic_id": ref_t["topic_id"] if ref_t else None,
                        "paper_code": ref_t["paper_code"] if ref_t else None,
                        "link": f"/pyqs?topic={ref_t['topic_id']}" if ref_t else "/pyqs",
                    }
                )
        else:
            rem = sh["revision_cap"]
            if allow_revision_spill:
                while rem > 0 and chunk_queue:
                    ch = chunk_queue[0]
                    if ch["minutes"] <= rem:
                        chunk_queue.popleft()
                        tasks.append(_make_topic_task(ch, ch["minutes"]))
                        rem -= ch["minutes"]
                    elif rem >= 5:
                        tasks.append(_make_topic_task(ch, rem))
                        ch["minutes"] -= rem
                        rem = 0
                    else:
                        break
            while rem >= 10 and sorted_rev_topics:
                rt = sorted_rev_topics[rev_idx % len(sorted_rev_topics)]
                rev_idx += 1
                block = 30 if rem >= 30 else rem
                tasks.append(
                    {
                        "type": "revision",
                        "title": f"Revise: {rt['title']}",
                        "minutes": block,
                        "topic_id": rt["id"],
                        "paper_code": rt.get("paper_code"),
                        "link": f"/guide#{rt['id']}",
                    }
                )
                rem -= block

        numbered_tasks: list[dict[str, Any]] = []
        for idx, t in enumerate(tasks):
            t_copy = dict(t)
            t_copy["id"] = f"{d.isoformat()}-{idx}"
            numbered_tasks.append(t_copy)

        results.append(
            {
                "plan_date": d,
                "phase": sh["phase"],
                "planned_minutes": sum(int(t["minutes"]) for t in numbered_tasks),
                "tasks": numbered_tasks,
                "notes": note_override or sh["notes"],
            }
        )

    # Drain any small leftover chunks onto the last non-rest learning (or revision) day
    if chunk_queue:
        target_day = None
        for r in reversed(results):
            if r["planned_minutes"] > 0 and (
                r["phase"] in ("foundation", "practice") or allow_revision_spill
            ):
                target_day = r
                break
        if target_day is not None:
            d_iso = target_day["plan_date"].isoformat()
            while chunk_queue:
                ch = chunk_queue.popleft()
                t_task = _make_topic_task(ch, ch["minutes"])
                t_task["id"] = f"{d_iso}-{len(target_day['tasks'])}"
                target_day["tasks"].append(t_task)
                target_day["planned_minutes"] += int(ch["minutes"])

    return results


def build_days(
    topics: list[dict[str, Any]],
    start: date,
    end: date,
    weekday_hours: float,
    weekend_hours: float,
    rest_day: int | None = None,
    revision_buffer_pct: int = 22,
    daily_review_pct: int = 25,
    focus_weights: dict[str, float] | None = None,
    min_written_share: float = 0.2,
    paper_durations: dict[str, int] | None = None,
) -> list[dict[str, Any]]:
    if end < start:
        raise ValueError("end_date must be on or after start_date")

    total_days = (end - start).days + 1
    dates = [start + timedelta(days=i) for i in range(total_days)]
    fw = dict(DEFAULT_FOCUS_WEIGHTS)
    if focus_weights:
        fw.update(focus_weights)
    durations = dict(DEFAULT_PAPER_DURATIONS)
    if paper_durations:
        durations.update(paper_durations)

    shells = _build_day_shells(
        dates=dates,
        all_start=start,
        total_plan_days=total_days,
        weekday_hours=weekday_hours,
        weekend_hours=weekend_hours,
        rest_day=rest_day,
        revision_buffer_pct=revision_buffer_pct,
        daily_review_pct=daily_review_pct,
        paper_durations=durations,
    )

    available_topic_minutes = sum(
        sh["topic_cap"] for sh in shells if not sh["is_rest"] and sh["phase"] in ("foundation", "practice")
    )
    targets = _compute_topic_targets(topics, available_topic_minutes, fw, min_written_share)
    chunk_queue = _interleave_chunks(topics, targets)
    return _populate_shells(shells, topics, chunk_queue, allow_revision_spill=False)


def _paper_durations_from_exam(exam: Exam) -> dict[str, int]:
    durations = dict(DEFAULT_PAPER_DURATIONS)
    for p in (exam.config_json or {}).get("papers") or []:
        if p.get("code") and p.get("duration_min"):
            durations[str(p["code"])] = int(p["duration_min"])
    return durations


def _topics_from_db(db: Session, exam_id: str) -> list[dict[str, Any]]:
    rows = (
        db.execute(
            select(SyllabusNode)
            .where(SyllabusNode.exam_id == exam_id, SyllabusNode.level == "topic")
            .order_by(SyllabusNode.paper_code, SyllabusNode.order_index)
        )
        .scalars()
        .all()
    )
    return [
        {
            "id": r.id,
            "title": r.title,
            "paper_code": r.paper_code or "paper_1",
            "est_hours": r.est_hours,
            "weightage": r.weightage,
            "priority": r.priority,
            "is_skill_test": r.is_skill_test,
            "order_index": r.order_index,
        }
        for r in rows
    ]


def day_status(day: StudyPlanDay, is_past: bool = False) -> str:
    tasks = list(day.tasks_json or [])
    completed = set(day.completed_task_ids_json or [])
    if not tasks and day.planned_minutes == 0:
        return "done" if is_past else "pending"
    task_ids = {str(t.get("id")) for t in tasks if t.get("id")}
    done_count = len(task_ids & completed)
    if task_ids and done_count == len(task_ids):
        return "done"
    if done_count > 0 or day.actual_minutes_logged > 0:
        return "partial"
    if is_past and day.planned_minutes > 0:
        return "missed"
    return "pending"


def create_plan(db: Session, exam: Exam, payload: dict[str, Any]) -> tuple[StudyPlan, list[StudyPlanDay]]:
    defaults = (exam.config_json or {}).get("planner_defaults") or {}
    rev_buf = int(
        payload.get("revision_buffer_pct")
        if payload.get("revision_buffer_pct") is not None
        else defaults.get("revision_buffer_pct", 22)
    )
    daily_rev = int(
        payload.get("daily_review_pct")
        if payload.get("daily_review_pct") is not None
        else defaults.get("daily_review_pct", 25)
    )
    min_share = float(defaults.get("min_written_paper_share", 0.2))
    focus_weights = dict(defaults.get("focus_weights") or DEFAULT_FOCUS_WEIGHTS)
    if payload.get("focus_weights"):
        focus_weights.update({k: float(v) for k, v in payload["focus_weights"].items()})

    existing_active = (
        db.execute(
            select(StudyPlan).where(StudyPlan.exam_id == exam.id, StudyPlan.is_active.is_(True))
        )
        .scalars()
        .all()
    )
    for p in existing_active:
        p.is_active = False

    plan = StudyPlan(
        exam_id=exam.id,
        start_date=payload["start_date"],
        end_date=payload["end_date"],
        weekday_hours=float(payload["weekday_hours"]),
        weekend_hours=float(payload["weekend_hours"]),
        rest_day=payload.get("rest_day"),
        revision_buffer_pct=rev_buf,
        daily_review_pct=daily_rev,
        focus_weights_json=focus_weights,
        is_active=True,
    )
    db.add(plan)
    db.flush()

    topics = _topics_from_db(db, exam.id)
    built = build_days(
        topics=topics,
        start=plan.start_date,
        end=plan.end_date,
        weekday_hours=plan.weekday_hours,
        weekend_hours=plan.weekend_hours,
        rest_day=plan.rest_day,
        revision_buffer_pct=plan.revision_buffer_pct,
        daily_review_pct=plan.daily_review_pct,
        focus_weights=focus_weights,
        min_written_share=min_share,
        paper_durations=_paper_durations_from_exam(exam),
    )

    day_rows: list[StudyPlanDay] = []
    for d in built:
        row = StudyPlanDay(
            plan_id=plan.id,
            plan_date=d["plan_date"],
            phase=d["phase"],
            planned_minutes=d["planned_minutes"],
            tasks_json=list(d["tasks"]),
            completed_task_ids_json=[],
            actual_minutes_logged=0,
            notes=d.get("notes", ""),
            status="pending",
        )
        db.add(row)
        day_rows.append(row)

    db.commit()
    db.refresh(plan)
    return plan, day_rows


def rebalance(db: Session, plan: StudyPlan, today: date) -> dict[str, Any]:
    exam = db.get(Exam, plan.exam_id)
    all_days = list(
        db.execute(
            select(StudyPlanDay)
            .where(StudyPlanDay.plan_id == plan.id)
            .order_by(StudyPlanDay.plan_date.asc())
        )
        .scalars()
        .all()
    )

    preserved: list[StudyPlanDay] = []
    future: list[StudyPlanDay] = []
    for d in all_days:
        if d.plan_date < today:
            d.status = day_status(d, is_past=True)
            preserved.append(d)
        elif d.plan_date == today:
            has_progress = bool(d.completed_task_ids_json) or d.actual_minutes_logged > 0
            if has_progress:
                d.status = day_status(d, is_past=False)
                preserved.append(d)
            else:
                future.append(d)
        else:
            future.append(d)

    if not future:
        db.commit()
        return {
            "preserved_days": len(preserved),
            "rebuilt_days": 0,
            "compressed": False,
            "remaining_topic_minutes": 0,
        }

    remaining_by_topic: dict[str, int] = defaultdict(int)
    for d in preserved:
        done_ids = set(d.completed_task_ids_json or [])
        for t in d.tasks_json or []:
            if t.get("type") in ("topic_study", "skill_practice") and t.get("topic_id"):
                if str(t.get("id")) not in done_ids:
                    remaining_by_topic[str(t["topic_id"])] += int(t["minutes"])

    for d in future:
        for t in d.tasks_json or []:
            if t.get("type") in ("topic_study", "skill_practice") and t.get("topic_id"):
                remaining_by_topic[str(t["topic_id"])] += int(t["minutes"])

    topics = _topics_from_db(db, plan.exam_id)
    total_plan_days = (plan.end_date - plan.start_date).days + 1
    durations = _paper_durations_from_exam(exam) if exam else dict(DEFAULT_PAPER_DURATIONS)

    future_dates = [d.plan_date for d in future]
    shells = _build_day_shells(
        dates=future_dates,
        all_start=plan.start_date,
        total_plan_days=total_plan_days,
        weekday_hours=plan.weekday_hours,
        weekend_hours=plan.weekend_hours,
        rest_day=plan.rest_day,
        revision_buffer_pct=plan.revision_buffer_pct,
        daily_review_pct=plan.daily_review_pct,
        paper_durations=durations,
    )

    total_remaining = sum(remaining_by_topic.values())
    learning_cap = sum(
        sh["topic_cap"] for sh in shells if not sh["is_rest"] and sh["phase"] in ("foundation", "practice")
    )
    revision_cap = sum(
        sh["revision_cap"] for sh in shells if not sh["is_rest"] and sh["phase"] == "revision"
    )
    total_available_cap = learning_cap + revision_cap

    compressed = False
    targets: dict[str, int] = {t["id"]: int(remaining_by_topic.get(t["id"], 0)) for t in topics}
    if total_remaining > total_available_cap and total_available_cap > 0:
        compressed = True
        scale = total_available_cap / total_remaining
        for tid, mins in list(targets.items()):
            if mins > 0:
                targets[tid] = max(5, _round5(mins * scale))
        # Adjust rounding residual
        diff = total_available_cap - sum(targets.values())
        non_zero = sorted([k for k, v in targets.items() if v > 0], key=lambda k: targets[k], reverse=True)
        idx = 0
        guard = 0
        while abs(diff) >= 5 and non_zero and guard < 10000:
            tid = non_zero[idx % len(non_zero)]
            if diff > 0:
                targets[tid] += 5
                diff -= 5
            elif targets[tid] > 5:
                targets[tid] -= 5
                diff += 5
            idx += 1
            guard += 1

    chunk_queue = _interleave_chunks(topics, targets)
    rebuilt = _populate_shells(
        shells=shells,
        topics=topics,
        chunk_queue=chunk_queue,
        allow_revision_spill=True,
        note_override="Compressed after rebalance" if compressed else "",
    )

    rebuilt_by_date = {r["plan_date"]: r for r in rebuilt}
    for row in future:
        new_day = rebuilt_by_date[row.plan_date]
        row.phase = new_day["phase"]
        row.planned_minutes = new_day["planned_minutes"]
        row.tasks_json = list(new_day["tasks"])
        row.completed_task_ids_json = []
        row.actual_minutes_logged = 0
        row.notes = new_day["notes"]
        row.status = "pending"

    db.commit()
    return {
        "preserved_days": len(preserved),
        "rebuilt_days": len(future),
        "compressed": compressed,
        "remaining_topic_minutes": sum(targets.values()),
    }
