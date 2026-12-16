from __future__ import annotations

from fastapi.testclient import TestClient

from backend.main import app
from backend.security import SESSION_COOKIE_NAME


def test_wrong_pin_rejected(client: TestClient) -> None:
    res = client.post("/api/auth/login", json={"pin": "000000"})
    assert res.status_code == 401


def test_login_cookie_flags_and_me(client: TestClient) -> None:
    res = client.post("/api/auth/login", json={"pin": "123456"})
    assert res.status_code == 200
    assert res.json() == {"role": "learner"}

    set_cookie = res.headers.get("set-cookie", "")
    assert SESSION_COOKIE_NAME in set_cookie
    assert "httponly" in set_cookie.lower()
    assert "samesite=lax" in set_cookie.lower()

    me = client.get("/api/auth/me")
    assert me.status_code == 200
    assert me.json() == {"role": "learner"}


def test_unauthenticated_and_tampered_cookie_rejected(client: TestClient) -> None:
    res = client.get("/api/auth/me")
    assert res.status_code == 401

    client.cookies.set(SESSION_COOKIE_NAME, "tampered.invalid.token")
    res2 = client.get("/api/exams/active")
    assert res2.status_code == 401


def test_role_guards(learner_client: TestClient, admin_client: TestClient) -> None:
    assert learner_client.get("/api/admin/inventory").status_code == 403
    assert admin_client.get("/api/admin/inventory").status_code == 200


def test_csrf_header_required(db) -> None:  # type: ignore[no-untyped-def]
    with TestClient(app) as raw_client:
        login = raw_client.post("/api/auth/login", json={"pin": "123456"})
        assert login.status_code == 200
        # Missing X-Requested-With header on state-changing endpoint -> 403
        res = raw_client.post("/api/auth/logout")
        assert res.status_code == 403


def test_logout_clears_session(learner_client: TestClient) -> None:
    assert learner_client.get("/api/auth/me").status_code == 200
    out = learner_client.post("/api/auth/logout")
    assert out.status_code == 200
    assert learner_client.get("/api/auth/me").status_code == 401
