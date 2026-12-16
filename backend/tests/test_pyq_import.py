from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.models import Pyq
from backend.services.pyq_import import import_pyqs, parse_csv, parse_json


SAMPLE_CSV = """year,paper_code,subject,topic_id,topic_title,question_text,option_a,option_b,option_c,option_d,correct_option,explanation,source_note
2022,paper_1,Indian Constitution,p1-polity-fr,,Which Article guarantees Right to Life and Personal Liberty?,Article 19,Article 20,Article 21,Article 22,C,Article 21 protects life and personal liberty.,Test CSV
2022,paper_2,Mathematics,p2-math-pct,,What is 25% of 240?,40,50,60,80,2,25% of 240 is 60.,Test CSV
"""

SAMPLE_JSON = """[
  {
    "year": 2022,
    "paper_code": "paper_3",
    "subject": "English",
    "topic_id": "p3-eng-vocab",
    "question_text": "Choose the antonym of 'Optimistic':",
    "options": ["Hopeful", "Pessimistic", "Bright", "Cheerful"],
    "correct_option": "B",
    "explanation": "Pessimistic is the opposite of optimistic."
  }
]"""


def test_pyq_csv_json_dedupe_and_dry_run(db: Session) -> None:
    initial = db.execute(select(func.count()).select_from(Pyq)).scalar_one()

    csv_items = parse_csv(SAMPLE_CSV)
    assert len(csv_items) == 2
    assert csv_items[0]["correct_option_index"] == 2  # C -> 2
    assert csv_items[1]["correct_option_index"] == 2  # 2 -> 2

    # Dry run inserts nothing
    dry = import_pyqs(db, "opsc-aso", csv_items, dry_run=True)
    assert dry["inserted"] == 2
    assert dry["dry_run"] is True
    assert db.execute(select(func.count()).select_from(Pyq)).scalar_one() == initial

    # Real import inserts 2
    real = import_pyqs(db, "opsc-aso", csv_items, dry_run=False)
    assert real["inserted"] == 2
    assert real["duplicates"] == 0
    assert db.execute(select(func.count()).select_from(Pyq)).scalar_one() == initial + 2

    # Re-import deduplicates
    dup = import_pyqs(db, "opsc-aso", csv_items, dry_run=False)
    assert dup["inserted"] == 0
    assert dup["duplicates"] == 2

    # JSON import
    json_items = parse_json(SAMPLE_JSON)
    jres = import_pyqs(db, "opsc-aso", json_items, dry_run=False)
    assert jres["inserted"] == 1
    assert db.execute(select(func.count()).select_from(Pyq)).scalar_one() == initial + 3
