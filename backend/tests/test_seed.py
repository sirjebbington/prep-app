from __future__ import annotations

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
    assert 35 <= counts["cards"] <= 45
    assert counts["pyqs"] == 20
    assert counts["source_profiles"] >= 4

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
