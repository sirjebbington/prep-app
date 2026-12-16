from __future__ import annotations

from datetime import datetime, time, timedelta, timezone

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.models import Card, Exam, SyllabusNode
from backend.services.srs import build_queue, review_card
from backend.utils import cloze_render, content_hash, get_app_tz, now_utc, today_local


def test_new_card_review_sets_state_and_future_due(db: Session) -> None:
    card = db.execute(select(Card).where(Card.exam_id == "opsc-aso")).scalars().first()
    assert card is not None
    now = now_utc()
    res = review_card(db, card, rating=3, now=now, exam_date=None)
    db.commit()

    assert card.fsrs_state_json is not None
    assert res["due_at"] > now
    assert card.lapses == 0
    assert card.is_leech is False


def test_exam_date_interval_cap(db: Session) -> None:
    card = db.execute(select(Card).where(Card.exam_id == "opsc-aso")).scalars().first()
    assert card is not None

    ref_now = now_utc()
    ex_date = today_local(ref_now) + timedelta(days=3)
    exam_cutoff = datetime.combine(ex_date, time.min, tzinfo=get_app_tz()).astimezone(timezone.utc)

    cur_now = ref_now
    for i in range(8):
        rating = 4 if i % 2 == 0 else 3
        res = review_card(db, card, rating=rating, now=cur_now, exam_date=ex_date)
        assert res["due_at"] <= exam_cutoff
        assert card.due_at is not None and card.due_at <= exam_cutoff
        cur_now = cur_now + timedelta(hours=6)


def test_leech_auto_flag_after_four_lapses(db: Session) -> None:
    card = db.execute(select(Card).where(Card.exam_id == "opsc-aso")).scalars().first()
    assert card is not None

    t = now_utc()
    review_card(db, card, rating=3, now=t)
    assert card.lapses == 0

    for i in range(4):
        t = t + timedelta(minutes=15)
        review_card(db, card, rating=1, now=t)

    assert card.lapses == 4
    assert card.is_leech is True


def test_queue_balance_cap_leech_and_ca_filters(db: Session) -> None:
    exam = db.get(Exam, "opsc-aso")
    assert exam is not None
    topic = db.execute(
        select(SyllabusNode).where(SyllabusNode.exam_id == "opsc-aso", SyllabusNode.level == "topic")
    ).scalars().first()
    assert topic is not None

    now = now_utc()
    past_due = now - timedelta(hours=2)
    cur_ym = today_local(now).strftime("%Y-%m")
    old_ym = "2020-01"

    # Create 10 static due cards and 10 CA due cards (freshly due)
    for i in range(10):
        front_s = f"Static due test question number {i}"
        db.add(
            Card(
                exam_id=exam.id,
                topic_id=topic.id,
                card_type="basic",
                front=front_s,
                back=f"Static answer {i}",
                is_current_affairs=False,
                status="published",
                content_hash=content_hash("basic", front_s, f"Static answer {i}"),
                fsrs_state_json={"state": 2, "stability": 5.0},
                due_at=past_due - timedelta(minutes=i),
                lapses=4 if i == 0 else 0,
                is_leech=(i == 0),
            )
        )
        front_c = f"CA due test question number {i}"
        db.add(
            Card(
                exam_id=exam.id,
                topic_id=topic.id,
                card_type="basic",
                front=front_c,
                back=f"CA answer {i}",
                is_current_affairs=True,
                event_month=cur_ym if i < 8 else old_ym,
                status="published",
                content_hash=content_hash("basic", front_c, f"CA answer {i}"),
                fsrs_state_json={"state": 2, "stability": 5.0},
                due_at=past_due - timedelta(minutes=i),
            )
        )
    db.commit()

    # 60/40 static/CA ratio on limit=10 -> 6 static, 4 CA
    q = build_queue(db, exam, now=now, mode="due", limit=10)
    assert len(q["cards"]) == 10
    ca_cnt = sum(1 for c in q["cards"] if c["is_current_affairs"])
    static_cnt = len(q["cards"]) - ca_cnt
    assert static_cnt == 6
    assert ca_cnt == 4

    # New cap respected
    q_cap = build_queue(db, exam, now=now, mode="due", new_cap=3, limit=100)
    assert q_cap["counts"]["new_cap_remaining"] == 3
    new_in_q = [c for c in q_cap["cards"] if c["is_new"]]
    assert len(new_in_q) <= 3

    # Leech filter
    q_leech = build_queue(db, exam, now=now, leech=True)
    assert len(q_leech["cards"]) >= 1
    assert all(c["is_leech"] for c in q_leech["cards"])

    # CA months filter excludes 2020-01 cards
    q_ca = build_queue(db, exam, now=now, mode="all", ca_months=6)
    assert len(q_ca["cards"]) >= 8
    assert all(c["is_current_affairs"] and c["event_month"] is not None for c in q_ca["cards"])
    assert not any(c["event_month"] == old_ym for c in q_ca["cards"])


def test_cloze_render() -> None:
    text = "The {{c1::Paika Rebellion::Event}} happened in {{c2::1817}}."
    assert cloze_render(text, reveal=False) == "The [Event] happened in [...]."
    assert cloze_render(text, reveal=True) == "The Paika Rebellion happened in 1817."


def test_batch_review_idempotency(learner_client: TestClient, db: Session) -> None:
    card = db.execute(select(Card).where(Card.exam_id == "opsc-aso")).scalars().first()
    assert card is not None
    payload = {
        "reviews": [
            {
                "card_id": card.id,
                "rating": 3,
                "reviewed_at": now_utc().isoformat(),
                "client_review_id": "offline-rev-001",
            }
        ]
    }
    res1 = learner_client.post("/api/cards/reviews/batch", json=payload)
    assert res1.status_code == 200
    assert res1.json() == {"applied": 1, "skipped": 0}

    res2 = learner_client.post("/api/cards/reviews/batch", json=payload)
    assert res2.status_code == 200
    assert res2.json() == {"applied": 0, "skipped": 1}
