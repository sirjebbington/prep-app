from __future__ import annotations

import os
import tempfile
from pathlib import Path

# Configure isolated SQLite test database BEFORE importing backend modules
_TEST_TMP_DIR = Path(tempfile.mkdtemp(prefix="prep_app_tests_"))
_TEST_DB_PATH = _TEST_TMP_DIR / "test.db"

os.environ["DATABASE_URL"] = f"sqlite:///{_TEST_DB_PATH}"
os.environ["LEARNER_PIN"] = "123456"
os.environ["ADMIN_PIN"] = "999999"
os.environ["SESSION_SECRET"] = "test-secret-key-for-pytest"
os.environ["COOKIE_SECURE"] = "false"
os.environ["AUTO_INIT_DB"] = "false"
os.environ["APP_TZ"] = "Asia/Kolkata"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from backend.config import get_settings  # noqa: E402

get_settings.cache_clear()

from backend.db import Base, SessionLocal, engine, init_db  # noqa: E402
from backend.main import app  # noqa: E402
from backend.security import CSRF_HEADER_NAME, CSRF_HEADER_VALUE, reset_rate_limiter  # noqa: E402
from backend.seed import load_seed  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
SEED_PATH = REPO_ROOT / "seeds" / "opsc_aso.json"


@pytest.fixture()
def db() -> Session:
    reset_rate_limiter()
    import backend.models  # noqa: F401

    Base.metadata.drop_all(bind=engine)
    init_db(engine)
    session = SessionLocal()
    try:
        load_seed(session, SEED_PATH)
        yield session
    finally:
        session.close()


@pytest.fixture()
def client(db: Session) -> TestClient:
    with TestClient(app) as c:
        c.headers.update({CSRF_HEADER_NAME: CSRF_HEADER_VALUE})
        yield c


@pytest.fixture()
def learner_client(client: TestClient) -> TestClient:
    res = client.post("/api/auth/login", json={"pin": "123456"})
    assert res.status_code == 200
    assert res.json()["role"] == "learner"
    return client


@pytest.fixture()
def admin_client(db: Session) -> TestClient:
    with TestClient(app) as c:
        c.headers.update({CSRF_HEADER_NAME: CSRF_HEADER_VALUE})
        res = c.post("/api/auth/login", json={"pin": "999999"})
        assert res.status_code == 200
        assert res.json()["role"] == "admin"
        yield c
