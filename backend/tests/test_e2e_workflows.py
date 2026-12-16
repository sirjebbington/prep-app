from __future__ import annotations

from datetime import date, timedelta

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.models import Card
from backend.security import reset_rate_limiter
from backend.services.ingestion import ingest_cards
from backend.utils import now_utc, today_local


def test_full_learner_journey_plan_srs_pyq_mocks_stats(
    learner_client: TestClient,
    db: Session,
) -> None:
    # 1. Active exam & bilingual syllabus tree
    ex = learner_client.get("/api/exams/active")
    assert ex.status_code == 200
    ex_data = ex.json()
    assert ex_data["id"] == "opsc-aso"
    assert len(ex_data["config"]["papers"]) == 4
    assert len(ex_data["prep_guide_markdown"]) > 2000

    syl = learner_client.get("/api/syllabus")
    assert syl.status_code == 200
    tree = syl.json()
    assert len(tree) == 4
    assert sum(p["card_count"] for p in tree) >= 420
    assert sum(p["pyq_count"] for p in tree) >= 400

    # 2. Study Plan creation -> Today view -> Task completion & minutes -> Rebalance
    today = today_local()
    plan_res = learner_client.post(
        "/api/plans",
        json={
            "start_date": today.isoformat(),
            "end_date": (today + timedelta(days=89)).isoformat(),
            "weekday_hours": 4.0,
            "weekend_hours": 6.0,
            "rest_day": None,
        },
    )
    assert plan_res.status_code == 200
    assert plan_res.json()["days_count"] == 90

    today_res = learner_client.get("/api/plans/today")
    assert today_res.status_code == 200
    today_payload = today_res.json()
    assert today_payload["plan"] is not None
    assert today_payload["day"] is not None
    day_id = today_payload["day"]["id"]
    first_task_id = today_payload["day"]["tasks"][0]["id"]

    patch_res = learner_client.patch(
        f"/api/plans/days/{day_id}",
        json={
            "completed_task_ids": [first_task_id],
            "actual_minutes_logged": 45,
            "notes": "Completed morning FSRS review block.",
        },
    )
    assert patch_res.status_code == 200
    assert patch_res.json()["status"] in ("partial", "done")
    assert patch_res.json()["actual_minutes_logged"] == 45

    rebal = learner_client.post("/api/plans/active/rebalance")
    assert rebal.status_code == 200
    assert rebal.json()["preserved_days"] >= 1

    # 3. Flashcard Queue Filters + Reviews + Confidence Calibration + Leech Flagging + Batch Sync
    q_odia = learner_client.get("/api/cards/queue?mode=all&subject=opsc-aso:p3-odia")
    assert q_odia.status_code == 200
    assert len(q_odia.json()["cards"]) >= 40

    q_ca = learner_client.get("/api/cards/queue?mode=all&ca_months=36")
    assert q_ca.status_code == 200
    assert len(q_ca.json()["cards"]) >= 45

    # Review 6 MCQ cards with 'fifty_fifty' (5 right, 1 wrong -> positive EV verdict!)
    q_all = learner_client.get("/api/cards/queue?mode=all&limit=200").json()["cards"]
    mcq_cards = [c for c in q_all if c["card_type"] == "mcq"][:6]
    assert len(mcq_cards) == 6
    for idx, card in enumerate(mcq_cards):
        is_right = idx < 5
        rev = learner_client.post(
            f"/api/cards/{card['id']}/review",
            json={
                "rating": 3 if is_right else 1,
                "confidence": "fifty_fifty",
                "is_correct": is_right,
                "time_taken_ms": 9500,
                "client_review_id": f"e2e-ff-{idx}",
            },
        )
        assert rev.status_code == 200
        # Exam-date interval cap verified against active 90-day study plan end_date
        due_date = date.fromisoformat(rev.json()["due_at"][:10])
        assert due_date <= today + timedelta(days=90)

    # Bookmark card and verify bookmarked queue filter
    bm_card_id = mcq_cards[0]["id"]
    bm_res = learner_client.post(f"/api/cards/{bm_card_id}/bookmark")
    assert bm_res.status_code == 200
    assert bm_res.json()["bookmarked"] is True
    q_bm = learner_client.get("/api/cards/queue?mode=all&bookmarked=true").json()["cards"]
    assert any(c["id"] == bm_card_id for c in q_bm)

    # Trigger 4 lapses on a card -> Leech Deck filter catches it
    leech_target = q_all[10]["id"]
    learner_client.post(f"/api/cards/{leech_target}/review", json={"rating": 3})
    for _ in range(4):
        l_res = learner_client.post(f"/api/cards/{leech_target}/review", json={"rating": 1})
        assert l_res.status_code == 200
    assert l_res.json()["is_leech"] is True
    q_leech = learner_client.get("/api/cards/queue?leech=true").json()["cards"]
    assert any(c["id"] == leech_target for c in q_leech)

    # Offline batch sync idempotency
    batch_payload = {
        "reviews": [
            {
                "card_id": q_all[11]["id"],
                "rating": 3,
                "reviewed_at": now_utc().isoformat(),
                "client_review_id": "e2e-offline-batch-1",
            }
        ]
    }
    b1 = learner_client.post("/api/cards/reviews/batch", json=batch_payload)
    b2 = learner_client.post("/api/cards/reviews/batch", json=batch_payload)
    assert b1.json() == {"applied": 1, "skipped": 0}
    assert b2.json() == {"applied": 0, "skipped": 1}

    # 4. PYQ Studio: filters, bookmark, Send to Flashcards -> pyq_only queue
    pyq_meta = learner_client.get("/api/pyqs/meta").json()
    assert pyq_meta["total"] >= 400
    p_list = learner_client.get("/api/pyqs?paper=paper_3&subject=opsc-aso:p3-odia").json()
    assert len(p_list) >= 100

    first_pyq = p_list[0]
    p_bm = learner_client.post(f"/api/pyqs/{first_pyq['id']}/bookmark")
    assert p_bm.status_code == 200 and p_bm.json()["is_bookmarked"] is True

    to_card = learner_client.post(f"/api/pyqs/{first_pyq['id']}/to-card")
    assert to_card.status_code == 200
    conv_id = to_card.json()["id"]
    # Idempotent second call returns same card
    to_card_2 = learner_client.post(f"/api/pyqs/{first_pyq['id']}/to-card")
    assert to_card_2.json()["id"] == conv_id

    q_pyq_only = learner_client.get("/api/cards/queue?mode=all&pyq_only=true").json()["cards"]
    assert any(c["id"] == conv_id for c in q_pyq_only)

    # 5. Full-Length Timed Mocks across ALL 3 written papers + Topic Drill + CA Drill
    for paper_code, exp_q, exp_dur in [
        ("paper_1", 100, 5400),
        ("paper_2", 100, 5400),
        ("paper_3", 200, 7200),
    ]:
        ms = learner_client.post(
            "/api/mocks/start",
            json={"mode": "pyq_paper", "paper_code": paper_code},
        )
        assert ms.status_code == 200, f"Failed start for {paper_code}: {ms.text}"
        mdata = ms.json()
        assert mdata["full_paper"] is True
        assert mdata["duration_sec"] == exp_dur
        assert len(mdata["questions"]) == exp_q

    # Topic drill & CA drill
    td = learner_client.post(
        "/api/mocks/start",
        json={"mode": "topic_drill", "paper_code": "paper_2", "topic_id": "opsc-aso:p2-math-pct", "count": 10},
    )
    assert td.status_code == 200 and len(td.json()["questions"]) >= 5

    cad = learner_client.post("/api/mocks/start", json={"mode": "ca_drill", "count": 15})
    assert cad.status_code == 200 and len(cad.json()["questions"]) >= 10
    cad_body = cad.json()
    cad_sub = learner_client.post(
        "/api/mocks/submit",
        json={
            "mode": "ca_drill",
            "refs": [q["ref"] for q in cad_body["questions"]],
            "answers": {q["ref"]: {"selected": 0, "marked": False} for q in cad_body["questions"][:10]},
            "duration_sec": 240,
        },
    )
    assert cad_sub.status_code == 200
    assert cad_sub.json()["attempted"] == 10

    # 6. Stats Dashboard & Confidence Calibration
    dash = learner_client.get("/api/stats/dashboard")
    assert dash.status_code == 200
    ddata = dash.json()
    assert ddata["streak_days"] >= 1
    assert ddata["cards"]["reviews_today"] >= 10
    assert ddata["cards"]["leeches"] >= 1
    assert ddata["confidence"]["fifty_fifty_verdict"] == "positive"
    assert len(ddata["recent_mocks"]) >= 1
    assert len(ddata["reviews_14d"]) == 14


def test_admin_workflows_and_multi_exam_switching(
    admin_client: TestClient,
    db: Session,
) -> None:
    # 1. Inventory reflects expanded dataset
    inv = admin_client.get("/api/admin/inventory")
    assert inv.status_code == 200
    inv_data = inv.json()
    assert inv_data["cards"]["published"] >= 420
    assert inv_data["pyqs"] >= 400
    assert inv_data["enabled_sources"] >= 15
    assert inv_data["topics"] == 92

    # 2. Stage pending cards -> Inbox -> Edit -> 409 duplicate check -> Bulk approve/reject
    ingest_res = ingest_cards(
        db,
        "opsc-aso",
        [
            {
                "card_type": "basic",
                "front": "E2E staged card A: Which river flows past Cuttack?",
                "back": "Mahanadi and Kathajodi rivers.",
                "topic_id": "p1-geo-odisha",
            },
            {
                "card_type": "basic",
                "front": "E2E staged card B: Which city hosts Orissa High Court?",
                "back": "Cuttack.",
                "topic_id": "p1-polity-judiciary",
            },
        ],
        auto_publish=False,
    )
    assert ingest_res["inserted"] == 2

    inbox = admin_client.get("/api/admin/inbox?status=pending_review").json()
    assert len(inbox) == 2
    c_a, c_b = inbox[0], inbox[1]

    # Edit card A
    edit_ok = admin_client.patch(
        f"/api/admin/cards/{c_a['id']}",
        json={"explanation": "Updated via E2E admin moderation workflow."},
    )
    assert edit_ok.status_code == 200

    # 409 conflict when editing card B to duplicate card A
    edit_dup = admin_client.patch(
        f"/api/admin/cards/{c_b['id']}",
        json={"front": c_a["front"], "back": c_a["back"]},
    )
    assert edit_dup.status_code == 409

    # Bulk approve card A, reject card B
    assert admin_client.post("/api/admin/cards/bulk", json={"ids": [c_a["id"]], "action": "approve"}).json() == {"updated": 1}
    assert admin_client.post("/api/admin/cards/bulk", json={"ids": [c_b["id"]], "action": "reject"}).json() == {"updated": 1}
    assert db.get(Card, c_a["id"]).status == "published"  # type: ignore[union-attr]
    assert db.get(Card, c_b["id"]).status == "archived"  # type: ignore[union-attr]

    # 3. Admin PYQ CSV import dry-run + commit
    csv_body = (
        "year,paper_code,subject,topic_id,topic_title,question_text,"
        "option_a,option_b,option_c,option_d,correct_option,explanation,source_note\n"
        "2024,paper_1,Indian Constitution,p1-polity-fr,,E2E Admin CSV: Which Article defines 'State' for Part III?,"
        "Article 12,Article 13,Article 14,Article 15,A,Article 12 defines 'State' for Part III Fundamental Rights.,E2E CSV\n"
    )
    dry = admin_client.post("/api/admin/pyqs/import", json={"format": "csv", "content": csv_body, "dry_run": True})
    assert dry.status_code == 200 and dry.json()["inserted"] == 1 and dry.json()["dry_run"] is True
    real = admin_client.post("/api/admin/pyqs/import", json={"format": "csv", "content": csv_body, "dry_run": False})
    assert real.status_code == 200 and real.json()["inserted"] == 1

    # 4. Source profile create & toggle
    src_create = admin_client.post(
        "/api/admin/sources",
        json={
            "name": "E2E Test Odisha Gazette Feed",
            "source_type": "search_query",
            "url_or_query": "Odisha Gazette notification",
            "default_topic_id": "p1-ca-odisha",
            "is_current_affairs": True,
            "enabled": True,
        },
    )
    assert src_create.status_code == 200
    src_id = src_create.json()["id"]
    src_toggle = admin_client.patch(f"/api/admin/sources/{src_id}", json={"enabled": False})
    assert src_toggle.status_code == 200 and src_toggle.json()["enabled"] is False

    # 5. Multi-Exam Import & Active Exam Switching (osssc-ri <-> opsc-aso)
    second_exam_seed = {
        "exam": {
            "id": "osssc-ri",
            "name": "OSSSC Revenue Inspector (RI)",
            "code": "OSSSC-RI",
            "is_active": False,
            "negative_marking": 0.33,
            "total_written_marks": 180,
            "config": {
                "short_name": "OSSSC RI",
                "papers": [
                    {"code": "paper_1", "title": "General Awareness & Arithmetic", "questions": 100, "marks": 100, "duration_min": 90, "sec_per_question": 54, "is_written": True}
                ],
                "sectional_qualifying_pct": {"UR": 35, "SC": 30},
            },
            "prep_guide_markdown": "# OSSSC RI Guide\n\nFocused preparation.",
        },
        "syllabus": [
            {
                "id": "ri-p1",
                "level": "paper",
                "paper_code": "paper_1",
                "title": "Paper I: General Awareness",
                "children": [
                    {
                        "id": "ri-ga",
                        "level": "subject",
                        "title": "Odisha GK",
                        "children": [
                            {"id": "ri-ga-od", "level": "topic", "title": "Odisha Districts & Revenue", "weightage": 9, "est_hours": 5, "priority": "very_high"}
                        ],
                    }
                ],
            }
        ],
        "cards": [
            {
                "topic_id": "ri-ga-od",
                "card_type": "basic",
                "front": "How many revenue divisions exist in Odisha?",
                "back": "Three revenue divisions: Central (Cuttack), Northern (Sambalpur), and Southern (Berhampur).",
                "explanation": "Each division is headed by a Revenue Divisional Commissioner (RDC).",
            }
        ],
        "pyqs": [
            {
                "year": 2023,
                "paper_code": "paper_1",
                "subject": "Odisha GK",
                "topic_id": "ri-ga-od",
                "question_text": "Where is the headquarters of Odisha's Southern Revenue Division located?",
                "options": ["Cuttack", "Sambalpur", "Berhampur", "Balasore"],
                "correct_option_index": 2,
                "explanation": "Berhampur (Ganjam district) is the headquarters of the Southern RDC.",
            }
        ],
    }

    imp_ex = admin_client.post("/api/admin/exams/import", json=second_exam_seed)
    assert imp_ex.status_code == 200
    assert imp_ex.json()["cards"] == 1

    act_ri = admin_client.post("/api/admin/exams/osssc-ri/activate")
    assert act_ri.status_code == 200 and act_ri.json()["is_active"] is True

    # Confirm active exam, syllabus, card queue, and PYQs switched dynamically!
    assert admin_client.get("/api/exams/active").json()["id"] == "osssc-ri"
    assert admin_client.get("/api/exams/active").json()["negative_marking"] == 0.33
    assert len(admin_client.get("/api/cards/queue?mode=all").json()["cards"]) == 1
    assert len(admin_client.get("/api/pyqs").json()) == 1

    # Switch back cleanly to opsc-aso
    act_aso = admin_client.post("/api/admin/exams/opsc-aso/activate")
    assert act_aso.status_code == 200
    assert admin_client.get("/api/exams/active").json()["id"] == "opsc-aso"


def test_login_rate_limiter_enforces_429(client: TestClient) -> None:
    reset_rate_limiter()
    for _ in range(10):
        res = client.post("/api/auth/login", json={"pin": "000000"})
        assert res.status_code == 401
    blocked = client.post("/api/auth/login", json={"pin": "123456"})
    assert blocked.status_code == 429
    reset_rate_limiter()
