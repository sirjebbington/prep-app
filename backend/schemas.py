from __future__ import annotations

from datetime import date, datetime
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field


# --- Auth ---
class LoginIn(BaseModel):
    pin: str = Field(min_length=4, max_length=16)


class RoleOut(BaseModel):
    role: Literal["learner", "admin"]


# --- Exams & Syllabus ---
class ExamSummaryOut(BaseModel):
    id: str
    name: str
    code: str
    is_active: bool
    negative_marking: float
    total_written_marks: int


class ExamDetailOut(ExamSummaryOut):
    config: dict[str, Any]
    prep_guide_markdown: str


class SyllabusTreeNodeOut(BaseModel):
    id: str
    parent_id: Optional[str] = None
    level: str
    title: str
    title_local: Optional[str] = None
    order_index: int
    weightage: int
    est_hours: float
    priority: str
    is_skill_test: bool
    paper_code: Optional[str] = None
    card_count: int = 0
    pyq_count: int = 0
    mastery_pct: float = 0.0
    children: list["SyllabusTreeNodeOut"] = Field(default_factory=list)


# --- Cards & SRS ---
class CardOut(BaseModel):
    id: str
    card_type: str
    front: str
    back: str
    options: Optional[list[str]] = None
    correct_option_index: Optional[int] = None
    explanation: str = ""
    mnemonic_note: Optional[str] = None
    is_current_affairs: bool = False
    event_month: Optional[str] = None
    source_url: Optional[str] = None
    source_ref: Optional[str] = None
    topic_id: str
    topic_title: str = ""
    paper_code: Optional[str] = None
    tags: list[str] = Field(default_factory=list)
    status: str = "published"
    due_at: Optional[datetime] = None
    lapses: int = 0
    is_leech: bool = False
    is_new: bool = True


class QueueCountsOut(BaseModel):
    due: int
    new_available: int
    new_cap_remaining: int
    leeches: int


class CardQueueOut(BaseModel):
    cards: list[CardOut]
    counts: QueueCountsOut


class ReviewIn(BaseModel):
    rating: int = Field(ge=1, le=4)
    confidence: Optional[Literal["sure", "fifty_fifty", "guess", "skip"]] = None
    is_correct: Optional[bool] = None
    time_taken_ms: Optional[int] = Field(default=None, ge=0)
    reviewed_at: Optional[datetime] = None
    client_review_id: Optional[str] = Field(default=None, max_length=64)


class BatchReviewItemIn(ReviewIn):
    card_id: str


class BatchReviewIn(BaseModel):
    reviews: list[BatchReviewItemIn]


class ReviewOut(BaseModel):
    card_id: str
    due_at: datetime
    state: int
    lapses: int
    is_leech: bool
    interval_days: float


class BatchReviewOut(BaseModel):
    applied: int
    skipped: int


# --- PYQs ---
class PyqOut(BaseModel):
    id: int
    exam_id: str
    topic_id: Optional[str] = None
    topic_title: str = ""
    year: int
    paper_code: str
    subject: str
    question_text: str
    options: list[str]
    correct_option_index: int
    explanation: str
    source_note: Optional[str] = None
    is_bookmarked: bool
    converted_card_id: Optional[str] = None


# --- Mocks ---
class MockStartIn(BaseModel):
    mode: Literal["pyq_paper", "topic_drill", "ca_drill"]
    paper_code: Optional[str] = None
    year: Optional[int] = None
    topic_id: Optional[str] = None
    count: int = Field(default=20, ge=1, le=200)


class MockQuestionOut(BaseModel):
    ref: str
    question_text: str
    options: list[str]
    subject: str = ""
    topic_title: str = ""


class MockStartOut(BaseModel):
    mode: str
    paper_code: Optional[str] = None
    year: Optional[int] = None
    duration_sec: int
    full_paper: bool
    negative_marking: float
    questions: list[MockQuestionOut]


class MockAnswerIn(BaseModel):
    selected: Optional[int] = None
    marked: bool = False


class MockSubmitIn(BaseModel):
    mode: Literal["pyq_paper", "topic_drill", "ca_drill"]
    paper_code: Optional[str] = None
    year: Optional[int] = None
    refs: list[str]
    answers: dict[str, MockAnswerIn] = Field(default_factory=dict)
    duration_sec: int = Field(default=0, ge=0)


# --- Study Plans ---
class PlanCreateIn(BaseModel):
    start_date: date
    end_date: date
    weekday_hours: float = Field(gt=0, le=18)
    weekend_hours: float = Field(gt=0, le=18)
    rest_day: Optional[int] = Field(default=None, ge=0, le=6)
    revision_buffer_pct: Optional[int] = Field(default=None, ge=5, le=50)
    daily_review_pct: Optional[int] = Field(default=None, ge=10, le=60)
    focus_weights: Optional[dict[str, float]] = None


class PlanDayPatchIn(BaseModel):
    completed_task_ids: Optional[list[str]] = None
    actual_minutes_logged: Optional[int] = Field(default=None, ge=0, le=1440)
    notes: Optional[str] = None


class PlanDayOut(BaseModel):
    id: int
    plan_id: int
    plan_date: date
    phase: str
    planned_minutes: int
    tasks: list[dict[str, Any]]
    completed_task_ids: list[str]
    actual_minutes_logged: int
    notes: str
    status: str


class PlanOut(BaseModel):
    id: int
    exam_id: str
    start_date: date
    end_date: date
    weekday_hours: float
    weekend_hours: float
    rest_day: Optional[int]
    revision_buffer_pct: int
    daily_review_pct: int
    focus_weights: dict[str, float]
    is_active: bool
    created_at: datetime


# --- Admin ---
class BulkCardsActionIn(BaseModel):
    ids: list[str]
    action: Literal["approve", "reject", "archive"]


class AdminCardPatchIn(BaseModel):
    topic_id: Optional[str] = None
    card_type: Optional[Literal["basic", "cloze", "mcq"]] = None
    front: Optional[str] = None
    back: Optional[str] = None
    options: Optional[list[str]] = None
    correct_option_index: Optional[int] = None
    explanation: Optional[str] = None
    mnemonic_note: Optional[str] = None
    is_current_affairs: Optional[bool] = None
    event_month: Optional[str] = None
    source_url: Optional[str] = None
    tags: Optional[list[str]] = None
    status: Optional[Literal["pending_review", "published", "archived"]] = None


class AdminPyqImportIn(BaseModel):
    format: Literal["json", "csv"]
    content: str
    dry_run: bool = False


class SourceProfileIn(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    source_type: Literal["rss", "webpage", "search_query"]
    url_or_query: str = Field(min_length=2, max_length=1024)
    default_topic_id: Optional[str] = None
    is_current_affairs: bool = True
    enabled: bool = True


class SourceProfilePatchIn(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=200)
    source_type: Optional[Literal["rss", "webpage", "search_query"]] = None
    url_or_query: Optional[str] = Field(default=None, min_length=2, max_length=1024)
    default_topic_id: Optional[str] = None
    is_current_affairs: Optional[bool] = None
    enabled: Optional[bool] = None


SyllabusTreeNodeOut.model_rebuild()
