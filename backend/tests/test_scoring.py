from __future__ import annotations

from fastapi.testclient import TestClient

from backend.services.scoring import break_even_accuracy, guess_ev, score, sectional_check


def test_negative_marking_score_math() -> None:
    items = (
        [{"selected": 0, "correct": 0}] * 60
        + [{"selected": 1, "correct": 0}] * 20
        + [{"selected": None, "correct": 0}] * 20
    )
    res = score(items, negative_marking=0.25)
    assert res == {
        "attempted": 80,
        "correct": 60,
        "wrong": 20,
        "skipped": 20,
        "net_score": 55.0,
    }


def test_sectional_qualifying_cutoffs() -> None:
    pct_map = {"UR": 35, "SEBC": 35, "SC": 30, "ST": 30, "PwD": 28}

    # Paper I / II (100 marks)
    r34 = {x["category"]: x["passed"] for x in sectional_check(34.0, 100, pct_map)}
    assert r34["UR"] is False
    assert r34["SC"] is True
    assert r34["PwD"] is True

    r35 = {x["category"]: x["passed"] for x in sectional_check(35.0, 100, pct_map)}
    assert r35["UR"] is True

    r30 = {x["category"]: x["passed"] for x in sectional_check(30.0, 100, pct_map)}
    assert r30["SC"] is True
    assert r30["UR"] is False

    r28 = {x["category"]: x["passed"] for x in sectional_check(28.0, 100, pct_map)}
    assert r28["PwD"] is True
    assert r28["SC"] is False

    # Paper III (200 marks -> UR requires 70)
    r69 = {x["category"]: x["passed"] for x in sectional_check(69.75, 200, pct_map)}
    assert r69["UR"] is False
    r70 = {x["category"]: x["passed"] for x in sectional_check(70.0, 200, pct_map)}
    assert r70["UR"] is True


def test_guess_ev_and_break_even() -> None:
    assert guess_ev(2, 0.25) == 0.375
    assert guess_ev(4, 0.25) == 0.0625
    assert break_even_accuracy(0.25) == 0.2


def test_mock_start_and_submit_end_to_end(learner_client: TestClient) -> None:
    start_res = learner_client.post(
        "/api/mocks/start",
        json={"mode": "pyq_paper", "paper_code": "paper_1"},
    )
    assert start_res.status_code == 200
    body = start_res.json()
    assert body["negative_marking"] == 0.25
    assert body["full_paper"] is True
    assert body["duration_sec"] == 5400
    assert len(body["questions"]) == 100
    # Answers must not be leaked in start response
    assert "correct_option_index" not in body["questions"][0]

    refs = [q["ref"] for q in body["questions"]]
    answers = {ref: {"selected": 0, "marked": False} for ref in refs[:-5]}
    sub_res = learner_client.post(
        "/api/mocks/submit",
        json={
            "mode": "pyq_paper",
            "paper_code": "paper_1",
            "refs": refs,
            "answers": answers,
            "duration_sec": 1800,
        },
    )
    assert sub_res.status_code == 200
    sub = sub_res.json()
    assert sub["total_questions"] == 100
    assert sub["attempted"] == 95
    assert sub["skipped"] == 5
    assert sub["net_score"] == round(sub["correct"] - 0.25 * sub["wrong"], 2)
    assert len(sub["sectional"]) == 5
    assert len(sub["review"]) == 100

    # Persisted and retrievable
    detail = learner_client.get(f"/api/mocks/{sub['id']}")
    assert detail.status_code == 200
    assert detail.json()["net_score"] == sub["net_score"]
