from __future__ import annotations

import re
from collections import Counter

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.models import Card, Pyq, SyllabusNode
from backend.utils import cloze_render

PLACEHOLDER_PATTERNS = [
    re.compile(r"\blorem\b", re.IGNORECASE),
    re.compile(r"\bipsum\b", re.IGNORECASE),
    re.compile(r"\btodo\b", re.IGNORECASE),
    re.compile(r"\btbd\b", re.IGNORECASE),
    re.compile(r"\bplaceholder\b", re.IGNORECASE),
    re.compile(r"\bdummy\b", re.IGNORECASE),
    re.compile(r"^option\s+[a-d]$", re.IGNORECASE),
]
ODIA_UNICODE_RE = re.compile(r"[\u0B00-\u0B7F]")
EVENT_MONTH_RE = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")


def _has_placeholder(text: str) -> bool:
    return any(p.search(text or "") for p in PLACEHOLDER_PATTERNS)


def test_complete_topic_coverage_and_no_duplicates(db: Session) -> None:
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
    cards = (
        db.execute(select(Card).where(Card.exam_id == "opsc-aso", Card.status == "published"))
        .scalars()
        .all()
    )
    pyqs = db.execute(select(Pyq).where(Pyq.exam_id == "opsc-aso")).scalars().all()

    assert len({c.content_hash for c in cards}) == len(cards)
    assert len({p.content_hash for p in pyqs}) == len(pyqs)

    card_counts = Counter(c.topic_id for c in cards)
    pyq_counts = Counter(p.topic_id for p in pyqs)

    for topic in topics:
        assert card_counts[topic.id] >= 4, f"{topic.id} has < 4 cards ({card_counts[topic.id]})"
        if not topic.is_skill_test:
            assert pyq_counts[topic.id] >= 1, f"Written topic {topic.id} has 0 PYQs"


def test_cards_quality_and_anti_hallucination_invariants(db: Session) -> None:
    cards = (
        db.execute(select(Card).where(Card.exam_id == "opsc-aso", Card.status == "published"))
        .scalars()
        .all()
    )
    ca_cards = [c for c in cards if c.is_current_affairs]
    assert len(ca_cards) >= 45

    for c in cards:
        assert len(c.front.strip()) >= 8
        assert len(c.back.strip()) >= 1
        assert not _has_placeholder(c.front)
        assert not _has_placeholder(c.back)

        if c.card_type == "mcq":
            assert c.options_json is not None and len(c.options_json) == 4
            assert len({o.strip().lower() for o in c.options_json}) == 4, (
                f"Duplicate options in MCQ card: {c.front}"
            )
            assert c.correct_option_index is not None and 0 <= c.correct_option_index <= 3
            for opt in c.options_json:
                assert opt.strip() and not _has_placeholder(opt)
            assert len(c.explanation.strip()) >= 25

        if c.card_type == "cloze":
            hidden = cloze_render(c.front, reveal=False)
            revealed = cloze_render(c.front, reveal=True)
            assert hidden != revealed, f"Cloze card failed to render deletion: {c.front}"

        if c.is_current_affairs:
            assert c.event_month is not None and EVENT_MONTH_RE.match(c.event_month), (
                f"CA card missing valid YYYY-MM event_month: {c.front}"
            )

        if ":p3-odia-" in c.topic_id:
            assert ODIA_UNICODE_RE.search(c.front + " " + c.back), (
                f"Odia card missing Odia Unicode text: {c.front}"
            )


def test_pyqs_quality_and_paper_balance(db: Session) -> None:
    pyqs = db.execute(select(Pyq).where(Pyq.exam_id == "opsc-aso")).scalars().all()
    by_paper = Counter(p.paper_code for p in pyqs)
    assert by_paper["paper_1"] >= 100
    assert by_paper["paper_2"] >= 100
    assert by_paper["paper_3"] >= 200

    p3_eng = [p for p in pyqs if p.paper_code == "paper_3" and p.topic_id and ":p3-eng-" in p.topic_id]
    p3_odia = [p for p in pyqs if p.paper_code == "paper_3" and p.topic_id and ":p3-odia-" in p.topic_id]
    assert len(p3_eng) >= 100
    assert len(p3_odia) >= 100

    for p in pyqs:
        assert len(p.question_text.strip()) >= 10
        assert not _has_placeholder(p.question_text)
        assert len(p.options_json) == 4
        assert len({o.strip().lower() for o in p.options_json}) == 4, (
            f"Duplicate options in PYQ: {p.question_text}"
        )
        assert 0 <= p.correct_option_index <= 3
        assert len(p.explanation.strip()) >= 25
        for opt in p.options_json:
            assert opt.strip() and not _has_placeholder(opt)
        if p.topic_id and ":p3-odia-" in p.topic_id:
            assert ODIA_UNICODE_RE.search(p.question_text + " " + " ".join(p.options_json)), (
                f"Odia PYQ missing Odia Unicode text: {p.question_text}"
            )
