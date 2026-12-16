from __future__ import annotations

from collections import Counter
from pathlib import Path
import unicodedata

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.models import Card, Exam, Pyq, SourceProfile, SyllabusNode
from backend.seed import load_seed

SEED_PATH = Path(__file__).resolve().parent.parent.parent / "seeds" / "opsc_aso.json"


def _table_counts(db: Session) -> dict[str, int]:
    return {
        "exams": db.execute(select(func.count()).select_from(Exam)).scalar_one(),
        "syllabus_nodes": db.execute(select(func.count()).select_from(SyllabusNode)).scalar_one(),
        "cards": db.execute(select(func.count()).select_from(Card)).scalar_one(),
        "pyqs": db.execute(select(func.count()).select_from(Pyq)).scalar_one(),
        "source_profiles": db.execute(select(func.count()).select_from(SourceProfile)).scalar_one(),
    }


def test_seed_is_idempotent(db: Session) -> None:
    before = _table_counts(db)
    load_seed(db, SEED_PATH)
    after = _table_counts(db)
    assert before == after


def test_opsc_aso_seed_integrity(db: Session) -> None:
    exam = db.get(Exam, "opsc-aso")
    assert exam is not None
    assert exam.is_active is True
    assert exam.negative_marking == 0.25
    assert exam.total_written_marks == 400

    cfg = exam.config_json
    papers = cfg["papers"]
    assert len(papers) == 4
    durations = {p["code"]: p["duration_min"] for p in papers}
    assert durations["paper_1"] == 90
    assert durations["paper_2"] == 90
    assert durations["paper_3"] == 120
    assert durations["paper_4"] == 60

    qual = cfg["sectional_qualifying_pct"]
    assert qual["UR"] == 35
    assert qual["SEBC"] == 35
    assert qual["SC"] == 30
    assert qual["ST"] == 30
    assert qual["PwD"] == 28

    counts = _table_counts(db)
    assert counts["cards"] >= 420
    assert counts["pyqs"] >= 400
    assert counts["source_profiles"] >= 15

    # Every syllabus topic across all 4 papers has published cards
    topics = (
        db.execute(
            select(SyllabusNode).where(
                SyllabusNode.exam_id == "opsc-aso",
                SyllabusNode.level == "topic",
            )
        )
        .scalars()
        .all()
    )
    assert len(topics) == 92
    card_counts = Counter(
        db.execute(
            select(Card.topic_id).where(Card.exam_id == "opsc-aso", Card.status == "published")
        )
        .scalars()
        .all()
    )
    for t in topics:
        assert card_counts[t.id] >= 4, f"Topic {t.id} has only {card_counts[t.id]} cards"

    # Full-paper PYQ capacity across all 3 written papers
    pyq_by_paper = Counter(
        db.execute(select(Pyq.paper_code).where(Pyq.exam_id == "opsc-aso")).scalars().all()
    )
    assert pyq_by_paper["paper_1"] >= 100
    assert pyq_by_paper["paper_2"] >= 100
    assert pyq_by_paper["paper_3"] >= 200

    odia_nodes = (
        db.execute(
            select(SyllabusNode).where(
                SyllabusNode.exam_id == "opsc-aso",
                SyllabusNode.title_local.is_not(None),
            )
        )
        .scalars()
        .all()
    )
    assert len(odia_nodes) >= 9

    def _nfc(s: str | None) -> str:
        return unicodedata.normalize("NFC", s or "")

    assert any(_nfc("ଓଡ଼ିଆ") in _nfc(n.title_local) for n in odia_nodes)
    assert any(_nfc("ଅନୁଚ୍ଛେଦ") in _nfc(n.title_local) for n in odia_nodes)
