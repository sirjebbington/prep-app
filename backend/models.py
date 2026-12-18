from __future__ import annotations

import uuid
from datetime import date, datetime
from typing import Any, Optional

from sqlalchemy import (
    JSON,
    Boolean,
    Date,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.db import Base, UTCDateTime
from backend.utils import now_utc


class Exam(Base):
    __tablename__ = "exams"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    code: Mapped[str] = mapped_column(String(64), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    negative_marking: Mapped[float] = mapped_column(Float, default=0.25, nullable=False)
    total_written_marks: Mapped[int] = mapped_column(Integer, default=400, nullable=False)
    config_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    prep_guide_markdown: Mapped[str] = mapped_column(Text, default="", nullable=False)


class SyllabusNode(Base):
    __tablename__ = "syllabus_nodes"

    id: Mapped[str] = mapped_column(String(128), primary_key=True)
    exam_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("exams.id", ondelete="CASCADE"), nullable=False, index=True
    )
    parent_id: Mapped[Optional[str]] = mapped_column(
        String(128), ForeignKey("syllabus_nodes.id", ondelete="CASCADE"), nullable=True, index=True
    )
    level: Mapped[str] = mapped_column(String(16), nullable=False)
    paper_code: Mapped[Optional[str]] = mapped_column(String(32), nullable=True, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    title_local: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    order_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    weightage: Mapped[int] = mapped_column(Integer, default=5, nullable=False)
    est_hours: Mapped[float] = mapped_column(Float, default=4.0, nullable=False)
    priority: Mapped[str] = mapped_column(String(16), default="moderate", nullable=False)
    is_skill_test: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class Card(Base):
    __tablename__ = "cards"
    __table_args__ = (
        UniqueConstraint("exam_id", "content_hash", name="uq_cards_exam_content_hash"),
        Index("ix_cards_exam_status_due", "exam_id", "status", "due_at"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    exam_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("exams.id", ondelete="CASCADE"), nullable=False
    )
    topic_id: Mapped[str] = mapped_column(
        String(128), ForeignKey("syllabus_nodes.id", ondelete="CASCADE"), nullable=False, index=True
    )
    card_type: Mapped[str] = mapped_column(String(16), nullable=False)
    front: Mapped[str] = mapped_column(Text, nullable=False)
    back: Mapped[str] = mapped_column(Text, default="", nullable=False)
    options_json: Mapped[Optional[list[str]]] = mapped_column(JSON, nullable=True)
    correct_option_index: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    explanation: Mapped[str] = mapped_column(Text, default="", nullable=False)
    mnemonic_note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_current_affairs: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    event_month: Mapped[Optional[str]] = mapped_column(String(7), nullable=True)
    source_url: Mapped[Optional[str]] = mapped_column(String(1024), nullable=True)
    source_ref: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    linked_static_card_ids: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    tags_json: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="published", nullable=False)
    content_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    fsrs_state_json: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)
    due_at: Mapped[Optional[datetime]] = mapped_column(UTCDateTime, nullable=True, index=True)
    lapses: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_leech: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, default=now_utc, nullable=False)


class ReviewLog(Base):
    __tablename__ = "review_logs"
    __table_args__ = (Index("ix_review_logs_exam_reviewed", "exam_id", "reviewed_at"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    card_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("cards.id", ondelete="CASCADE"), nullable=False, index=True
    )
    exam_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("exams.id", ondelete="CASCADE"), nullable=False
    )
    rating: Mapped[int] = mapped_column(Integer, nullable=False)
    confidence: Mapped[Optional[str]] = mapped_column(String(16), nullable=True)
    is_correct: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)
    time_taken_ms: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    reviewed_at: Mapped[datetime] = mapped_column(UTCDateTime, default=now_utc, nullable=False)
    client_review_id: Mapped[Optional[str]] = mapped_column(String(64), unique=True, nullable=True)


class Pyq(Base):
    __tablename__ = "pyqs"
    __table_args__ = (
        UniqueConstraint("exam_id", "content_hash", name="uq_pyqs_exam_content_hash"),
        Index("ix_pyqs_exam_paper_year", "exam_id", "paper_code", "year"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    exam_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("exams.id", ondelete="CASCADE"), nullable=False
    )
    topic_id: Mapped[Optional[str]] = mapped_column(
        String(128), ForeignKey("syllabus_nodes.id", ondelete="SET NULL"), nullable=True, index=True
    )
    year: Mapped[int] = mapped_column(Integer, nullable=False)
    paper_code: Mapped[str] = mapped_column(String(32), nullable=False)
    subject: Mapped[str] = mapped_column(String(128), default="", nullable=False)
    question_text: Mapped[str] = mapped_column(Text, nullable=False)
    options_json: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    correct_option_index: Mapped[int] = mapped_column(Integer, nullable=False)
    explanation: Mapped[str] = mapped_column(Text, default="", nullable=False)
    source_note: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    is_bookmarked: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    converted_card_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("cards.id", ondelete="SET NULL"), nullable=True
    )
    content_hash: Mapped[str] = mapped_column(String(64), nullable=False)


class MockAttempt(Base):
    __tablename__ = "mock_attempts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    exam_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("exams.id", ondelete="CASCADE"), nullable=False, index=True
    )
    mode: Mapped[str] = mapped_column(String(32), nullable=False)
    paper_code: Mapped[Optional[str]] = mapped_column(String(32), nullable=True)
    year: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    total_questions: Mapped[int] = mapped_column(Integer, nullable=False)
    attempted: Mapped[int] = mapped_column(Integer, nullable=False)
    correct: Mapped[int] = mapped_column(Integer, nullable=False)
    wrong: Mapped[int] = mapped_column(Integer, nullable=False)
    skipped: Mapped[int] = mapped_column(Integer, nullable=False)
    net_score: Mapped[float] = mapped_column(Float, nullable=False)
    duration_sec: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    answers_json: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, default=now_utc, nullable=False)


class StudyPlan(Base):
    __tablename__ = "study_plans"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    exam_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("exams.id", ondelete="CASCADE"), nullable=False, index=True
    )
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    weekday_hours: Mapped[float] = mapped_column(Float, nullable=False)
    weekend_hours: Mapped[float] = mapped_column(Float, nullable=False)
    rest_day: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    revision_buffer_pct: Mapped[int] = mapped_column(Integer, default=22, nullable=False)
    daily_review_pct: Mapped[int] = mapped_column(Integer, default=25, nullable=False)
    focus_weights_json: Mapped[dict[str, float]] = mapped_column(JSON, default=dict, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, default=now_utc, nullable=False)


class StudyPlanDay(Base):
    __tablename__ = "study_plan_days"
    __table_args__ = (UniqueConstraint("plan_id", "plan_date", name="uq_plan_days_plan_date"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    plan_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("study_plans.id", ondelete="CASCADE"), nullable=False, index=True
    )
    plan_date: Mapped[date] = mapped_column(Date, nullable=False)
    phase: Mapped[str] = mapped_column(String(24), nullable=False)
    planned_minutes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    tasks_json: Mapped[list[dict[str, Any]]] = mapped_column(JSON, default=list, nullable=False)
    completed_task_ids_json: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    actual_minutes_logged: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    notes: Mapped[str] = mapped_column(Text, default="", nullable=False)
    status: Mapped[str] = mapped_column(String(16), default="pending", nullable=False)


class SourceProfile(Base):
    __tablename__ = "source_profiles"
    __table_args__ = (UniqueConstraint("exam_id", "name", name="uq_source_profiles_exam_name"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    exam_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("exams.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    source_type: Mapped[str] = mapped_column(String(24), nullable=False)
    url_or_query: Mapped[str] = mapped_column(String(1024), nullable=False)
    default_topic_id: Mapped[Optional[str]] = mapped_column(
        String(128), ForeignKey("syllabus_nodes.id", ondelete="SET NULL"), nullable=True
    )
    is_current_affairs: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class StudyResource(Base):
    __tablename__ = "study_resources"
    __table_args__ = (
        UniqueConstraint("exam_id", "content_hash", name="uq_study_resources_exam_hash"),
        Index("ix_study_resources_exam_node", "exam_id", "node_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    exam_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("exams.id", ondelete="CASCADE"), nullable=False
    )
    node_id: Mapped[str] = mapped_column(
        String(128), ForeignKey("syllabus_nodes.id", ondelete="CASCADE"), nullable=False
    )
    paper_code: Mapped[Optional[str]] = mapped_column(String(32), nullable=True, index=True)
    title: Mapped[str] = mapped_column(String(300), nullable=False)
    resource_type: Mapped[str] = mapped_column(String(32), nullable=False)
    url: Mapped[Optional[str]] = mapped_column(String(1024), nullable=True)
    author_or_source: Mapped[str] = mapped_column(String(200), default="", nullable=False)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    community_note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    language: Mapped[str] = mapped_column(String(24), default="English", nullable=False)
    cost: Mapped[str] = mapped_column(String(16), default="free", nullable=False)
    difficulty: Mapped[str] = mapped_column(String(16), default="all", nullable=False)
    tags_json: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    is_curated: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    verified_meta_json: Mapped[Optional[dict[str, Any]]] = mapped_column(JSON, nullable=True)
    is_bookmarked: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    user_notes: Mapped[str] = mapped_column(Text, default="", nullable=False)
    user_rating: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    order_index: Mapped[int] = mapped_column(Integer, default=100, nullable=False)
    content_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = mapped_column(UTCDateTime, default=now_utc, nullable=False)
