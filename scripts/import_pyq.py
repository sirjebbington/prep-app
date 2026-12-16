#!/usr/bin/env python3
"""Import Previous Year Questions (JSON, CSV, or PDF text template extraction)."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from backend.db import SessionLocal, init_db  # noqa: E402
from backend.models import Exam  # noqa: E402
from backend.services.pyq_import import (  # noqa: E402
    import_pyqs,
    parse_csv,
    parse_json,
    pdf_to_template,
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Import PYQ files (.json, .csv, .pdf) into the database.")
    parser.add_argument("--exam", required=True, help="Target exam slug (e.g. opsc-aso)")
    parser.add_argument("--file", required=True, help="Path to .json, .csv, or .pdf paper")
    parser.add_argument("--dry-run", action="store_true", help="Validate without writing to DB")
    parser.add_argument("--year", type=int, default=2024, help="Default year for PDF template extraction")
    parser.add_argument("--paper", default="paper_1", help="Default paper_code for PDF template extraction")
    args = parser.parse_args(argv)

    in_path = Path(args.file)
    if not in_path.exists():
        print(f"File not found: {in_path}", file=sys.stderr)
        return 1

    ext = in_path.suffix.lower()
    if ext == ".pdf":
        out_path = REPO_ROOT / "staging" / f"pyq_template_{in_path.stem}.json"
        res = pdf_to_template(in_path, out_path, year=args.year, paper_code=args.paper)
        print(json.dumps(res, indent=2))
        print("\nPDF questions were extracted to a reviewable JSON template (not inserted yet).")
        print("Fill in correct_option_index (0..3) and topic_id, then import via:")
        print(f"  python scripts/import_pyq.py --exam {args.exam} --file {out_path}")
        return 0

    content = in_path.read_text(encoding="utf-8")
    if ext == ".json":
        items = parse_json(content)
    elif ext == ".csv":
        items = parse_csv(content)
    else:
        print(f"Unsupported file extension '{ext}'. Expected .json, .csv, or .pdf.", file=sys.stderr)
        return 1

    init_db()
    with SessionLocal() as db:
        exam = db.get(Exam, args.exam)
        if exam is None:
            print(f"Exam '{args.exam}' not found.", file=sys.stderr)
            return 1
        report = import_pyqs(db, exam.id, items, dry_run=args.dry_run)
        print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
