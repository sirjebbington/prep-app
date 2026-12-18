from __future__ import annotations

import argparse
import sys
from pathlib import Path

from sqlalchemy import func, select

from backend.config import get_settings
from backend.db import Base, SessionLocal, engine, init_db
from backend.models import (
    Card,
    Exam,
    MockAttempt,
    Pyq,
    ReviewLog,
    SourceProfile,
    StudyPlan,
    StudyPlanDay,
    StudyResource,
    SyllabusNode,
)
from backend.seed import load_seed

DEFAULT_SEED = "seeds/opsc_aso.json"


def _cmd_init_db(args: argparse.Namespace) -> int:
    init_db()
    print("Database schema initialized.")
    if args.seed is not None:
        seed_path = Path(args.seed)
        if not seed_path.exists():
            print(f"Seed file not found: {seed_path}", file=sys.stderr)
            return 1
        with SessionLocal() as db:
            counts = load_seed(db, seed_path)
        print(f"Seeded {seed_path}: {counts}")
    return 0


def _cmd_seed(args: argparse.Namespace) -> int:
    init_db()
    seed_path = Path(args.path)
    if not seed_path.exists():
        print(f"Seed file not found: {seed_path}", file=sys.stderr)
        return 1
    with SessionLocal() as db:
        counts = load_seed(db, seed_path)
    print(f"Seeded {seed_path}: {counts}")
    return 0


def _cmd_stats(_args: argparse.Namespace) -> int:
    tables = [
        ("exams", Exam),
        ("syllabus_nodes", SyllabusNode),
        ("cards", Card),
        ("review_logs", ReviewLog),
        ("pyqs", Pyq),
        ("mock_attempts", MockAttempt),
        ("study_plans", StudyPlan),
        ("study_plan_days", StudyPlanDay),
        ("source_profiles", SourceProfile),
        ("study_resources", StudyResource),
    ]
    with SessionLocal() as db:
        for name, model in tables:
            count = db.execute(select(func.count()).select_from(model)).scalar_one()
            print(f"{name}: {count}")
    return 0


def _cmd_reset_db(args: argparse.Namespace) -> int:
    if not args.yes:
        print("Refusing to reset database without --yes.", file=sys.stderr)
        return 1
    url = get_settings().DATABASE_URL
    if not url.startswith("sqlite") and not args.force:
        print(
            "Refusing to reset non-SQLite database without --force.",
            file=sys.stderr,
        )
        return 1
    import backend.models  # noqa: F401

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    print("Database reset and schema recreated.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m backend.cli", description="Prep-app DB CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init-db", help="Initialize database schema and optionally seed")
    p_init.add_argument(
        "--seed",
        nargs="?",
        const=DEFAULT_SEED,
        default=None,
        help=f"Seed file to load after init (default if flag passed: {DEFAULT_SEED})",
    )
    p_init.set_defaults(func=_cmd_init_db)

    p_seed = sub.add_parser("seed", help="Load a seed JSON file idempotently")
    p_seed.add_argument("path", help="Path to seed JSON file")
    p_seed.set_defaults(func=_cmd_seed)

    p_stats = sub.add_parser("stats", help="Print row counts per table")
    p_stats.set_defaults(func=_cmd_stats)

    p_reset = sub.add_parser("reset-db", help="Drop and recreate all tables")
    p_reset.add_argument("--yes", action="store_true", help="Confirm destructive reset")
    p_reset.add_argument("--force", action="store_true", help="Allow resetting non-SQLite DB")
    p_reset.set_defaults(func=_cmd_reset_db)

    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
