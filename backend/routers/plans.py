from __future__ import annotations

from datetime import date
from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.db import get_db
from backend.models import StudyPlan, StudyPlanDay
from backend.routers.exams import get_active_exam
from backend.schemas import PlanCreateIn, PlanDayOut, PlanDayPatchIn, PlanOut
from backend.security import require_user
from backend.services.planner import create_plan, day_status, rebalance
from backend.services.srs import exam_date_for
from backend.utils import today_local

router = APIRouter(prefix="/plans", tags=["plans"])


def _serialize_plan(p: StudyPlan) -> PlanOut:
    return PlanOut(
        id=p.id,
        exam_id=p.exam_id,
        start_date=p.start_date,
        end_date=p.end_date,
        weekday_hours=p.weekday_hours,
        weekend_hours=p.weekend_hours,
        rest_day=p.rest_day,
        revision_buffer_pct=p.revision_buffer_pct,
        daily_review_pct=p.daily_review_pct,
        focus_weights=dict(p.focus_weights_json or {}),
        is_active=p.is_active,
        created_at=p.created_at,
    )


def _serialize_day(d: StudyPlanDay) -> PlanDayOut:
    return PlanDayOut(
        id=d.id,
        plan_id=d.plan_id,
        plan_date=d.plan_date,
        phase=d.phase,
        planned_minutes=d.planned_minutes,
        tasks=list(d.tasks_json or []),
        completed_task_ids=list(d.completed_task_ids_json or []),
        actual_minutes_logged=d.actual_minutes_logged,
        notes=d.notes,
        status=d.status,
    )


def _get_active_plan(db: Session, exam_id: str) -> StudyPlan | None:
    return (
        db.execute(
            select(StudyPlan)
            .where(StudyPlan.exam_id == exam_id, StudyPlan.is_active.is_(True))
            .order_by(StudyPlan.created_at.desc())
        )
        .scalars()
        .first()
    )


@router.get("/today")
def get_today_plan(
    _role: str = Depends(require_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    exam = get_active_exam(db)
    today = today_local()
    plan = _get_active_plan(db, exam.id)
    ex_date = exam_date_for(db, exam)
    days_left = (ex_date - today).days if ex_date is not None else None

    if plan is None:
        return {
            "plan": None,
            "day": None,
            "exam_date": ex_date.isoformat() if ex_date else None,
            "days_left": days_left,
        }

    day = (
        db.execute(
            select(StudyPlanDay).where(
                StudyPlanDay.plan_id == plan.id,
                StudyPlanDay.plan_date == today,
            )
        )
        .scalars()
        .first()
    )
    return {
        "plan": _serialize_plan(plan).model_dump(mode="json"),
        "day": _serialize_day(day).model_dump(mode="json") if day else None,
        "exam_date": ex_date.isoformat() if ex_date else None,
        "days_left": days_left,
    }


@router.post("")
def post_plan(
    payload: PlanCreateIn,
    _role: str = Depends(require_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    if payload.end_date < payload.start_date:
        raise HTTPException(status_code=422, detail="end_date must be on or after start_date")
    exam = get_active_exam(db)
    plan, days = create_plan(db, exam, payload.model_dump())
    return {
        "plan": _serialize_plan(plan).model_dump(mode="json"),
        "days_count": len(days),
    }


@router.get("/active", response_model=PlanOut)
def get_active_plan(
    _role: str = Depends(require_user),
    db: Session = Depends(get_db),
) -> PlanOut:
    exam = get_active_exam(db)
    plan = _get_active_plan(db, exam.id)
    if plan is None:
        raise HTTPException(status_code=404, detail="No active study plan")
    return _serialize_plan(plan)


@router.get("/active/days", response_model=list[PlanDayOut])
def get_active_plan_days(
    start: Optional[date] = None,
    end: Optional[date] = None,
    _role: str = Depends(require_user),
    db: Session = Depends(get_db),
) -> list[PlanDayOut]:
    exam = get_active_exam(db)
    plan = _get_active_plan(db, exam.id)
    if plan is None:
        return []
    stmt = select(StudyPlanDay).where(StudyPlanDay.plan_id == plan.id)
    if start is not None:
        stmt = stmt.where(StudyPlanDay.plan_date >= start)
    if end is not None:
        stmt = stmt.where(StudyPlanDay.plan_date <= end)
    rows = db.execute(stmt.order_by(StudyPlanDay.plan_date.asc())).scalars().all()
    return [_serialize_day(r) for r in rows]


@router.patch("/days/{day_id}", response_model=PlanDayOut)
def patch_plan_day(
    day_id: int,
    payload: PlanDayPatchIn,
    _role: str = Depends(require_user),
    db: Session = Depends(get_db),
) -> PlanDayOut:
    day = db.get(StudyPlanDay, day_id)
    if day is None:
        raise HTTPException(status_code=404, detail="Study plan day not found")

    if payload.completed_task_ids is not None:
        day.completed_task_ids_json = list(dict.fromkeys(payload.completed_task_ids))
    if payload.actual_minutes_logged is not None:
        day.actual_minutes_logged = int(payload.actual_minutes_logged)
    if payload.notes is not None:
        day.notes = payload.notes

    day.status = day_status(day, is_past=(day.plan_date < today_local()))
    db.commit()
    db.refresh(day)
    return _serialize_day(day)


@router.post("/active/rebalance")
def post_rebalance(
    _role: str = Depends(require_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    exam = get_active_exam(db)
    plan = _get_active_plan(db, exam.id)
    if plan is None:
        raise HTTPException(status_code=404, detail="No active study plan")
    return rebalance(db, plan, today_local())
