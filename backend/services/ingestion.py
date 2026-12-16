from __future__ import annotations

import difflib
import json
import re
from pathlib import Path
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field, ValidationError, field_validator, model_validator
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.models import Card, Exam, SyllabusNode
from backend.utils import content_hash, has_cloze

EVENT_MONTH_RE = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")


class IngestCard(BaseModel):
    card_type: Literal["basic", "cloze", "mcq"]
    front: str = Field(min_length=5, max_length=1000)
    back: str = Field(default="", max_length=2000)
    options: Optional[list[str]] = None
    correct_option_index: Optional[int] = None
    explanation: str = ""
    mnemonic_note: Optional[str] = None
    topic_id: Optional[str] = None
    topic_title: Optional[str] = None
    is_current_affairs: bool = True
    event_month: Optional[str] = None
    source_url: Optional[str] = None
    source_ref: Optional[str] = None
    tags: list[str] = Field(default_factory=list)

    @field_validator("event_month")
    @classmethod
    def _validate_event_month(cls, val: Optional[str]) -> Optional[str]:
        if val is None or val == "":
            return None
        if not EVENT_MONTH_RE.match(val):
            raise ValueError("event_month must match YYYY-MM (01..12)")
        return val

    @model_validator(mode="after")
    def _validate_card_rules(self) -> "IngestCard":
        if self.card_type == "mcq":
            if not self.options or len(self.options) != 4 or any(not str(o).strip() for o in self.options):
                raise ValueError("MCQ cards require exactly 4 non-empty options")
            if self.correct_option_index is None or not (0 <= self.correct_option_index <= 3):
                raise ValueError("MCQ cards require correct_option_index between 0 and 3")
            if not self.back.strip():
                self.back = str(self.options[self.correct_option_index]).strip()
        elif self.card_type == "cloze":
            if not has_cloze(self.front):
                raise ValueError("Cloze cards must include at least one {{c1::...}} deletion in front")
        elif self.card_type == "basic":
            if not self.back.strip():
                raise ValueError("Basic cards require a non-empty back")
        return self


def parse_ai_output(text: str) -> list[dict[str, Any]]:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```[a-zA-Z0-9_-]*\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned).strip()

    first_brace = cleaned.find("{")
    first_bracket = cleaned.find("[")
    starts = [i for i in (first_brace, first_bracket) if i != -1]
    if not starts:
        raise ValueError("No JSON object or array found in AI output")
    start = min(starts)
    open_ch = cleaned[start]
    close_ch = "}" if open_ch == "{" else "]"
    end = cleaned.rfind(close_ch)
    if end == -1 or end < start:
        raise ValueError("Malformed JSON brackets in AI output")

    parsed = json.loads(cleaned[start : end + 1])
    if isinstance(parsed, list):
        return [x for x in parsed if isinstance(x, dict)]
    if isinstance(parsed, dict) and isinstance(parsed.get("cards"), list):
        return [x for x in parsed["cards"] if isinstance(x, dict)]
    raise ValueError("AI output JSON must be a list or an object with a 'cards' list")


def validate_items(raw: list[dict[str, Any]]) -> tuple[list[IngestCard], list[dict[str, Any]]]:
    valid: list[IngestCard] = []
    errors: list[dict[str, Any]] = []
    for idx, item in enumerate(raw):
        try:
            valid.append(IngestCard.model_validate(item))
        except ValidationError as exc:
            errors.append({"index": idx, "error": exc.errors()[0]["msg"]})
    return valid, errors


def resolve_topic(
    item: IngestCard | dict[str, Any],
    topics: list[SyllabusNode],
    exam_id: str,
    default_topic_id: str | None = None,
    ca_fallback_id: str | None = None,
) -> str | None:
    if not topics:
        return None
    by_id = {t.id: t.id for t in topics}
    prefix = f"{exam_id}:"
    by_short = {
        (t.id[len(prefix) :] if t.id.startswith(prefix) else t.id): t.id for t in topics
    }
    by_title = {t.title.strip().lower(): t.id for t in topics}
    titles_list = list(by_title.keys())

    raw_tid = item.topic_id if isinstance(item, IngestCard) else item.get("topic_id")
    raw_title = item.topic_title if isinstance(item, IngestCard) else item.get("topic_title")

    if raw_tid:
        s = str(raw_tid).strip()
        if s in by_id:
            return by_id[s]
        if s in by_short:
            return by_short[s]

    if raw_title:
        tl = str(raw_title).strip().lower()
        if tl in by_title:
            return by_title[tl]
        matches = difflib.get_close_matches(tl, titles_list, n=1, cutoff=0.6)
        if matches:
            return by_title[matches[0]]

    if default_topic_id:
        d = default_topic_id.strip()
        if d in by_id:
            return by_id[d]
        if d in by_short:
            return by_short[d]

    if ca_fallback_id and ca_fallback_id in by_id:
        return ca_fallback_id

    for t in topics:
        if "national" in t.title.lower() or "current" in t.title.lower():
            return t.id
    return topics[0].id


def ingest_cards(
    db: Session,
    exam_id: str,
    items: list[dict[str, Any]],
    auto_publish: bool = False,
    default_topic_id: str | None = None,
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
    if not topics:
        raise ValueError(f"No syllabus topics found for exam '{exam_id}'")

    ca_fallback = next(
        (t.id for t in topics if t.id.endswith(":p1-ca-national") or "current" in t.title.lower()),
        topics[0].id,
    )

    valid_cards, errors = validate_items(items)
    existing_hashes = set(
        db.execute(select(Card.content_hash).where(Card.exam_id == exam_id)).scalars().all()
    )
    batch_hashes: set[str] = set()

    inserted = 0
    duplicates = 0
    status_val = "published" if auto_publish else "pending_review"

    for card in valid_cards:
        ch = content_hash(card.card_type, card.front, card.back)
        if ch in existing_hashes or ch in batch_hashes:
            duplicates += 1
            continue
        batch_hashes.add(ch)

        topic_id = resolve_topic(
            card,
            topics=topics,
            exam_id=exam_id,
            default_topic_id=default_topic_id,
            ca_fallback_id=ca_fallback,
        )
        if not topic_id:
            errors.append({"index": -1, "error": "Could not resolve topic_id"})
            continue

        row = Card(
            exam_id=exam_id,
            topic_id=topic_id,
            card_type=card.card_type,
            front=card.front.strip(),
            back=card.back.strip(),
            options_json=list(card.options) if card.options is not None else None,
            correct_option_index=card.correct_option_index,
            explanation=card.explanation.strip(),
            mnemonic_note=card.mnemonic_note,
            is_current_affairs=card.is_current_affairs,
            event_month=card.event_month,
            source_url=card.source_url,
            source_ref=card.source_ref,
            tags_json=list(card.tags),
            status=status_val,
            content_hash=ch,
        )
        db.add(row)
        inserted += 1

    db.commit()
    return {
        "inserted": inserted,
        "duplicates": duplicates,
        "invalid": len(errors),
        "errors": errors,
    }


def build_prompt(
    exam: Exam,
    topics: list[SyllabusNode],
    articles: list[dict[str, Any]],
) -> str:
    nodes_by_id = {t.id: t for t in topics}
    topic_lines: list[str] = []
    for t in topics:
        if t.level != "topic":
            continue
        subj = nodes_by_id.get(t.parent_id) if t.parent_id else None
        paper = nodes_by_id.get(subj.parent_id) if subj and subj.parent_id else None
        path_parts = [p.title for p in (paper, subj, t) if p is not None]
        topic_lines.append(f"- `{t.id}` — {' > '.join(path_parts)}")

    schema_str = json.dumps(IngestCard.model_json_schema(), indent=2)
    articles_blocks: list[str] = []
    for idx, art in enumerate(articles, start=1):
        articles_blocks.append(
            f"### Article {idx}\n"
            f"- Title: {art.get('title', '')}\n"
            f"- Published: {art.get('published_date', '')} (event_month: {art.get('event_month', '')})\n"
            f"- Source URL: {art.get('source_url', '')}\n"
            f"- Suggested Topic: {art.get('default_topic_id', '')}\n"
            f"- Summary:\n{art.get('summary', '')}\n"
        )

    return (
        f"You are creating factually accurate, exam-grade spaced-repetition flashcards for **{exam.name}** ({exam.code}).\n\n"
        "## Rules\n"
        "1. Respond with ONLY valid JSON matching `{\"cards\": [...]}` — no prose or commentary outside the JSON.\n"
        "2. Generate 1–3 high-yield, objective, factual flashcards per relevant article. Skip celebrity, crime, opinion, or exam-irrelevant articles.\n"
        "3. Use a balanced mix of `mcq` (4 plausible options, `correct_option_index` 0..3), `cloze` (using `{{c1::answer}}` or `{{c1::answer::hint}}`), and `basic` cards.\n"
        "4. Map every card to an exact `topic_id` from the Allowed Topics list below.\n"
        "5. Populate `event_month` (`YYYY-MM`) from the article date and set `source_url` to the article URL.\n\n"
        "## Allowed Topics\n"
        + "\n".join(topic_lines)
        + "\n\n## Card JSON Schema\n```json\n"
        + schema_str
        + "\n```\n\n## Articles\n"
        + "\n".join(articles_blocks)
    )


def write_brief(
    path: Path | str,
    exam: Exam,
    topics: list[SyllabusNode],
    articles: list[dict[str, Any]],
) -> Path:
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    prompt = build_prompt(exam, topics, articles)
    footer = (
        "\n\n---\n"
        "## Next Step (Importing Generated Cards)\n"
        "Save the AI's JSON output to `staging/output.json` and run:\n"
        f"```bash\npython scripts/ingest.py --exam {exam.id} --import-json staging/output.json\n```\n"
    )
    out_path.write_text(prompt + footer, encoding="utf-8")
    return out_path
