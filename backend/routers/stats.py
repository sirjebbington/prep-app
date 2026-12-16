from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.db import get_db
from backend.routers.exams import get_active_exam
from backend.security import require_user
from backend.services.stats import confidence_stats, dashboard_stats

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("/dashboard")
def get_dashboard(
    _role: str = Depends(require_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    exam = get_active_exam(db)
    return dashboard_stats(db, exam)


@router.get("/confidence")
def get_confidence(
    _role: str = Depends(require_user),
    db: Session = Depends(get_db),
) -> dict[str, Any]:
    exam = get_active_exam(db)
    return confidence_stats(db, exam)
