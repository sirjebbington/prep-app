from __future__ import annotations

from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.models import Card, Exam, SyllabusNode
from backend.services.ingestion import ingest_cards, parse_ai_output, write_brief


def test_ingestion_validation_dedupe_fuzzy_topic_and_status(db: Session) -> None:
    items = [
        {
            "card_type": "basic",
            "front": "What is the capital city of Odisha?",
            "back": "Bhubaneswar",
            "topic_title": "Odisha Physical Geog",  # fuzzy match
            "is_current_affairs": False,
        },
        {
            "card_type": "mcq",
            "front": "Invalid MCQ with only three options here?",
            "options": ["One", "Two", "Three"],
            "correct_option_index": 0,
        },
        {
            "card_type": "cloze",
            "front": "Cloze card missing deletion syntax completely.",
            "back": "Something",
        },
        {
            # Case + whitespace duplicate of item 0
            "card_type": "basic",
            "front": "  what   is the CAPITAL city of odisha? ",
            "back": "bhubaneswar",
        },
    ]

    res = ingest_cards(db, "opsc-aso", items, auto_publish=False)
    assert res["inserted"] == 1
    assert res["duplicates"] == 1
    assert res["invalid"] == 2
    assert len(res["errors"]) == 2

    staged = db.execute(select(Card).where(Card.status == "pending_review")).scalars().all()
    assert len(staged) == 1
    assert staged[0].topic_id == "opsc-aso:p1-geo-odisha"

    # Auto-publish works
    res2 = ingest_cards(
        db,
        "opsc-aso",
        [
            {
                "card_type": "cloze",
                "front": "Cuttack sits at the apex of the {{c1::Mahanadi}} delta.",
                "back": "Mahanadi",
                "topic_id": "p1-geo-odisha",
            }
        ],
        auto_publish=True,
    )
    assert res2["inserted"] == 1
    published_card = db.execute(
        select(Card).where(Card.front.like("Cuttack sits%"))
    ).scalars().first()
    assert published_card is not None
    assert published_card.status == "published"


def test_parse_ai_output_variants() -> None:
    fenced = '```json\n{"cards": [{"card_type": "basic", "front": "Q1 here?", "back": "A1"}]}\n```'
    assert len(parse_ai_output(fenced)) == 1

    bare_list = 'Here is the JSON:\n[{"card_type": "basic", "front": "Q2 here?", "back": "A2"}]\nDone.'
    assert len(parse_ai_output(bare_list)) == 1


def test_write_brief_contains_schema(db: Session, tmp_path: Path) -> None:
    exam = db.get(Exam, "opsc-aso")
    assert exam is not None
    topics = db.execute(select(SyllabusNode).where(SyllabusNode.exam_id == "opsc-aso")).scalars().all()
    out = write_brief(
        tmp_path / "brief.md",
        exam=exam,
        topics=list(topics),
        articles=[
            {
                "title": "Odisha announces new scheme",
                "published_date": "2026-01-15",
                "event_month": "2026-01",
                "source_url": "https://example.org/news/1",
                "summary": "Details of scheme.",
            }
        ],
    )
    text = out.read_text(encoding="utf-8")
    assert "IngestCard" in text
    assert "opsc-aso:p1-ca-odisha" in text
    assert "--import-json" in text
