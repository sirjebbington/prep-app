from __future__ import annotations

import csv
import io
import json
import re
from pathlib import Path
from typing import Any, Optional

from pydantic import BaseModel, Field, ValidationError, field_validator
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.models import Pyq, SyllabusNode
from backend.services.ingestion import resolve_topic
from backend.utils import content_hash

LETTER_TO_IDX = {"A": 0, "B": 1, "C": 2, "D": 3}
QUESTION_SPLIT_RE = re.compile(r"^\s*(?:Q\.?\s*)?(\d{1,3})[.)]\s+", re.MULTILINE)
OPTION_SPLIT_RE = re.compile(r"(?:^|\s)\(?([A-Da-d])[.)]\s+")


class PyqIn(BaseModel):
    year: int = Field(ge=1990, le=2100)
    paper_code: str = Field(min_length=2, max_length=32)
    subject: str = ""
    topic_id: Optional[str] = None
    topic_title: Optional[str] = None
    question_text: str = Field(min_length=5, max_length=2000)
    options: list[str]
    correct_option_index: int = Field(ge=0, le=3)
    explanation: str = ""
    source_note: Optional[str] = None

    @field_validator("options")
    @classmethod
    def _validate_options(cls, val: list[str]) -> list[str]:
        cleaned = [str(o).strip() for o in val]
        if len(cleaned) != 4 or any(not o for o in cleaned):
            raise ValueError("PYQ must have exactly 4 non-empty options")
        return cleaned


def _parse_correct_option(raw: Any) -> int:
    if isinstance(raw, int):
        return raw
    s = str(raw).strip().upper()
    if s in LETTER_TO_IDX:
        return LETTER_TO_IDX[s]
    return int(s)


def parse_json(content: str) -> list[dict[str, Any]]:
    data = json.loads(content)
    if isinstance(data, dict) and isinstance(data.get("pyqs"), list):
        rows = data["pyqs"]
    elif isinstance(data, list):
        rows = data
    else:
        raise ValueError("PYQ JSON must be a list or an object containing a 'pyqs' list")
    out: list[dict[str, Any]] = []
    for item in rows:
        if not isinstance(item, dict):
            continue
        row = dict(item)
        if "correct_option_index" not in row and "correct_option" in row:
            try:
                row["correct_option_index"] = _parse_correct_option(row["correct_option"])
            except (ValueError, TypeError):
                row["correct_option_index"] = -1
        out.append(row)
    return out


def parse_csv(content: str) -> list[dict[str, Any]]:
    reader = csv.DictReader(io.StringIO(content))
    rows: list[dict[str, Any]] = []
    for raw in reader:
        if not any((v or "").strip() for v in raw.values()):
            continue
        try:
            correct_idx = _parse_correct_option(
                raw.get("correct_option") or raw.get("correct_option_index") or ""
            )
        except (ValueError, TypeError):
            correct_idx = -1
        try:
            year_val = int((raw.get("year") or "0").strip())
        except ValueError:
            year_val = 0

        rows.append(
            {
                "year": year_val,
                "paper_code": (raw.get("paper_code") or "paper_1").strip(),
                "subject": (raw.get("subject") or "").strip(),
                "topic_id": (raw.get("topic_id") or "").strip() or None,
                "topic_title": (raw.get("topic_title") or "").strip() or None,
                "question_text": (raw.get("question_text") or "").strip(),
                "options": [
                    (raw.get("option_a") or "").strip(),
                    (raw.get("option_b") or "").strip(),
                    (raw.get("option_c") or "").strip(),
                    (raw.get("option_d") or "").strip(),
                ],
                "correct_option_index": correct_idx,
                "explanation": (raw.get("explanation") or "").strip(),
                "source_note": (raw.get("source_note") or "").strip() or None,
            }
        )
    return rows


def import_pyqs(
    db: Session,
    exam_id: str,
    items: list[dict[str, Any]],
    dry_run: bool = False,
) -> dict[str, Any]:
    topics = list(
        db.execute(
            select(SyllabusNode).where(
                SyllabusNode.exam_id == exam_id,
                SyllabusNode.level == "topic",
            )
        )
        .scalars()
        .all()
    )
    existing_hashes = set(
        db.execute(select(Pyq.content_hash).where(Pyq.exam_id == exam_id)).scalars().all()
    )
    batch_hashes: set[str] = set()

    inserted = 0
    duplicates = 0
    errors: list[dict[str, Any]] = []

    for idx, raw in enumerate(items):
        try:
            model = PyqIn.model_validate(raw)
        except ValidationError as exc:
            errors.append({"index": idx, "error": exc.errors()[0]["msg"]})
            continue

        ch = content_hash(model.question_text, model.options)
        if ch in existing_hashes or ch in batch_hashes:
            duplicates += 1
            continue
        batch_hashes.add(ch)

        topic_id = None
        if topics and (model.topic_id or model.topic_title):
            topic_id = resolve_topic(
                {"topic_id": model.topic_id, "topic_title": model.topic_title},
                topics=topics,
                exam_id=exam_id,
            )

        if not dry_run:
            db.add(
                Pyq(
                    exam_id=exam_id,
                    topic_id=topic_id,
                    year=model.year,
                    paper_code=model.paper_code,
                    subject=model.subject,
                    question_text=model.question_text,
                    options_json=list(model.options),
                    correct_option_index=model.correct_option_index,
                    explanation=model.explanation,
                    source_note=model.source_note,
                    content_hash=ch,
                )
            )
        inserted += 1

    if not dry_run:
        db.commit()

    return {
        "inserted": inserted,
        "duplicates": duplicates,
        "invalid": len(errors),
        "errors": errors,
        "dry_run": dry_run,
    }


def pdf_to_template(
    pdf_path: Path | str,
    out_path: Path | str,
    year: int = 2024,
    paper_code: str = "paper_1",
) -> dict[str, Any]:
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise RuntimeError(
            "pypdf is required for PDF extraction. Install scripts/requirements.txt."
        ) from exc

    reader = PdfReader(str(pdf_path))
    full_text = "\n".join((page.extract_text() or "") for page in reader.pages)

    matches = list(QUESTION_SPLIT_RE.finditer(full_text))
    extracted: list[dict[str, Any]] = []
    for idx, m in enumerate(matches):
        start = m.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(full_text)
        block = full_text[start:end].strip()
        if not block:
            continue

        opt_matches = list(OPTION_SPLIT_RE.finditer(block))
        if opt_matches:
            q_text = block[: opt_matches[0].start()].strip()
            options: list[str] = []
            for o_idx, om in enumerate(opt_matches[:4]):
                o_start = om.end()
                o_end = opt_matches[o_idx + 1].start() if o_idx + 1 < len(opt_matches) else len(block)
                options.append(re.sub(r"\s+", " ", block[o_start:o_end]).strip())
            while len(options) < 4:
                options.append("")
        else:
            q_text = re.sub(r"\s+", " ", block).strip()
            options = ["", "", "", ""]

        extracted.append(
            {
                "year": year,
                "paper_code": paper_code,
                "subject": "",
                "topic_id": None,
                "question_text": re.sub(r"\s+", " ", q_text).strip(),
                "options": options,
                "correct_option_index": None,
                "explanation": "",
                "source_note": f"Extracted from {Path(pdf_path).name} — verify answer key before importing",
                "needs_review": True,
            }
        )

    out_file = Path(out_path)
    out_file.parent.mkdir(parents=True, exist_ok=True)
    out_file.write_text(json.dumps(extracted, indent=2, ensure_ascii=False), encoding="utf-8")
    return {"extracted_count": len(extracted), "output_path": str(out_file)}
