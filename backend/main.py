from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import func, select

from backend.config import get_settings
from backend.db import SessionLocal, init_db
from backend.models import Exam
from backend.routers import admin, auth, cards, exams, mocks, plans, pyqs, resources, stats
from backend.security import csrf_middleware
from backend.seed import load_seed

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SEED_PATH = REPO_ROOT / "seeds" / "opsc_aso.json"


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    if settings.AUTO_INIT_DB:
        init_db()
        with SessionLocal() as db:
            exam_count = db.execute(select(func.count()).select_from(Exam)).scalar_one()
            if exam_count == 0 and DEFAULT_SEED_PATH.exists():
                load_seed(db, DEFAULT_SEED_PATH)
    yield


app = FastAPI(title="Competitive Exam Prep PWA API", version="1.0.0", lifespan=lifespan)
app.middleware("http")(csrf_middleware)


@app.get("/api/health")
def health() -> dict[str, bool]:
    return {"ok": True}


app.include_router(auth.router, prefix="/api")
app.include_router(exams.router, prefix="/api")
app.include_router(cards.router, prefix="/api")
app.include_router(pyqs.router, prefix="/api")
app.include_router(resources.router, prefix="/api")
app.include_router(mocks.router, prefix="/api")
app.include_router(plans.router, prefix="/api")
app.include_router(stats.router, prefix="/api")
app.include_router(admin.router, prefix="/api")

_dist_dir = REPO_ROOT / "frontend" / "dist"
if get_settings().SERVE_FRONTEND and _dist_dir.exists():
    assets_dir = _dist_dir / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

    @app.get("/{full_path:path}")
    def serve_spa(full_path: str) -> FileResponse:
        candidate = _dist_dir / full_path
        if full_path and candidate.is_file():
            return FileResponse(candidate)
        return FileResponse(_dist_dir / "index.html")
