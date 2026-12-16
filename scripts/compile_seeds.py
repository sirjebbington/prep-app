#!/usr/bin/env python3
"""Compile, deduplicate, and strictly validate all OPSC ASO seed shards into seeds/."""
from __future__ import annotations

import importlib
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from backend.services.ingestion import IngestCard  # noqa: E402
from backend.services.pyq_import import PyqIn  # noqa: E402
from backend.utils import cloze_render, content_hash  # noqa: E402

SEEDS_DIR = REPO_ROOT / "seeds"
MAIN_SEED = SEEDS_DIR / "opsc_aso.json"
CARDS_OUT = SEEDS_DIR / "opsc_aso_cards.json"
PYQS_OUT = SEEDS_DIR / "opsc_aso_pyqs.json"

SHARD_MODULES = [
    "scripts.seed_builders.shard_p1_a",
    "scripts.seed_builders.shard_p1_b",
    "scripts.seed_builders.shard_p2_p4",
    "scripts.seed_builders.shard_p3_lang",
]

PLACEHOLDER_PATTERNS = [
    re.compile(r"\blorem\b", re.IGNORECASE),
    re.compile(r"\bipsum\b", re.IGNORECASE),
    re.compile(r"\btodo\b", re.IGNORECASE),
    re.compile(r"\btbd\b", re.IGNORECASE),
    re.compile(r"\bplaceholder\b", re.IGNORECASE),
    re.compile(r"\bdummy\b", re.IGNORECASE),
    re.compile(r"^option\s+[a-d]$", re.IGNORECASE),
]
ODIA_RE = re.compile(r"[\u0B00-\u0B7F]")


def _collect_topics(seed_data: dict[str, Any]) -> tuple[dict[str, str], set[str]]:
    topic_paper: dict[str, str] = {}
    written_topics: set[str] = set()

    def _walk(nodes: list[dict[str, Any]], paper_code: str | None = None, is_skill: bool = False) -> None:
        for n in nodes:
            pcode = n.get("paper_code") or paper_code
            skill = bool(n.get("is_skill_test", is_skill))
            if n.get("level") == "topic":
                tid = str(n["id"])
                topic_paper[tid] = str(pcode)
                if not skill:
                    written_topics.add(tid)
            if n.get("children"):
                _walk(n["children"], pcode, skill)

    _walk(seed_data.get("syllabus") or [])
    return topic_paper, written_topics


def _has_placeholder(text: str) -> bool:
    for pat in PLACEHOLDER_PATTERNS:
        if pat.search(text or ""):
            return True
    return False


def main() -> int:
    seed_data = json.loads(MAIN_SEED.read_text(encoding="utf-8"))
    topic_paper, written_topics = _collect_topics(seed_data)
    all_topics = set(topic_paper.keys())

    raw_cards: list[dict[str, Any]] = []
    raw_pyqs: list[dict[str, Any]] = []

    if CARDS_OUT.exists():
        raw_cards.extend(json.loads(CARDS_OUT.read_text(encoding="utf-8")))
    if PYQS_OUT.exists():
        raw_pyqs.extend(json.loads(PYQS_OUT.read_text(encoding="utf-8")))

    for mod_name in SHARD_MODULES:
        mod = importlib.import_module(mod_name)
        mod_cards = getattr(mod, "CARDS", [])
        mod_pyqs = getattr(mod, "PYQS", [])
        print(f"Loaded {mod_name}: {len(mod_cards)} cards, {len(mod_pyqs)} pyqs")
        raw_cards.extend(mod_cards)
        raw_pyqs.extend(mod_pyqs)

    # Deduplicate and validate cards
    seen_card_hashes: set[str] = set()
    clean_cards: list[dict[str, Any]] = []
    card_dups = 0
    for idx, item in enumerate(raw_cards):
        c = dict(item)
        tid = str(c.get("topic_id") or "").removeprefix("opsc-aso:")
        if tid not in all_topics:
            raise ValueError(f"Card #{idx} references unknown topic_id '{tid}': {c.get('front', '')[:80]}")
        c["topic_id"] = tid
        if "is_current_affairs" not in c:
            c["is_current_affairs"] = False

        validated = IngestCard.model_validate(c)
        if validated.card_type == "mcq":
            assert validated.options is not None and len({o.strip().lower() for o in validated.options}) == 4, (
                f"Card MCQ has duplicate options: {validated.front}"
            )
            for opt in validated.options:
                assert not _has_placeholder(opt), f"Placeholder option in card: {validated.front}"
        if validated.card_type == "cloze":
            assert cloze_render(validated.front, reveal=False) != cloze_render(validated.front, reveal=True), (
                f"Invalid cloze rendering: {validated.front}"
            )
        assert not _has_placeholder(validated.front) and not _has_placeholder(validated.back), (
            f"Placeholder text in card: {validated.front}"
        )
        if tid.startswith("p3-odia-"):
            assert ODIA_RE.search(validated.front + " " + validated.back), (
                f"Odia card missing Odia Unicode text ({tid}): {validated.front}"
            )

        ch = content_hash(validated.card_type, validated.front, validated.back)
        if ch in seen_card_hashes:
            card_dups += 1
            continue
        seen_card_hashes.add(ch)

        out_card: dict[str, Any] = {
            "topic_id": tid,
            "card_type": validated.card_type,
            "front": validated.front.strip(),
            "back": validated.back.strip(),
            "explanation": validated.explanation.strip(),
            "is_current_affairs": validated.is_current_affairs,
            "tags": list(validated.tags),
        }
        if validated.options is not None:
            out_card["options"] = [o.strip() for o in validated.options]
            out_card["correct_option_index"] = validated.correct_option_index
        if validated.mnemonic_note:
            out_card["mnemonic_note"] = validated.mnemonic_note.strip()
        if validated.event_month:
            out_card["event_month"] = validated.event_month
        if validated.source_url:
            out_card["source_url"] = validated.source_url
        clean_cards.append(out_card)

    # Deduplicate and validate PYQs
    seen_pyq_hashes: set[str] = set()
    clean_pyqs: list[dict[str, Any]] = []
    pyq_dups = 0
    for idx, item in enumerate(raw_pyqs):
        p = dict(item)
        tid = str(p.get("topic_id") or "").removeprefix("opsc-aso:")
        if tid not in all_topics:
            raise ValueError(f"PYQ #{idx} references unknown topic_id '{tid}': {p.get('question_text', '')[:80]}")
        p["topic_id"] = tid

        validated = PyqIn.model_validate(p)
        assert len({o.strip().lower() for o in validated.options}) == 4, (
            f"PYQ has duplicate options: {validated.question_text}"
        )
        assert len(validated.explanation.strip()) >= 25, (
            f"PYQ explanation too short ({len(validated.explanation)} chars): {validated.question_text}"
        )
        assert not _has_placeholder(validated.question_text), (
            f"Placeholder text in PYQ: {validated.question_text}"
        )
        for opt in validated.options:
            assert not _has_placeholder(opt), f"Placeholder option in PYQ: {validated.question_text}"
        if tid.startswith("p3-odia-"):
            assert ODIA_RE.search(validated.question_text + " " + " ".join(validated.options)), (
                f"Odia PYQ missing Odia Unicode text ({tid}): {validated.question_text}"
            )

        ch = content_hash(validated.question_text, validated.options)
        if ch in seen_pyq_hashes:
            pyq_dups += 1
            continue
        seen_pyq_hashes.add(ch)

        clean_pyqs.append(
            {
                "year": validated.year,
                "paper_code": validated.paper_code,
                "subject": validated.subject.strip(),
                "topic_id": tid,
                "question_text": validated.question_text.strip(),
                "options": [o.strip() for o in validated.options],
                "correct_option_index": validated.correct_option_index,
                "explanation": validated.explanation.strip(),
                "source_note": validated.source_note or "OPSC ASO Exam-Pattern Practice Question (Verified Answer Key)",
            }
        )

    # Coverage assertions
    card_by_topic = Counter(c["topic_id"] for c in clean_cards)
    pyq_by_topic = Counter(p["topic_id"] for p in clean_pyqs)
    pyq_by_paper = Counter(p["paper_code"] for p in clean_pyqs)
    ca_cards = [c for c in clean_cards if c["is_current_affairs"]]

    missing_card_topics = sorted(t for t in all_topics if card_by_topic[t] < 4)
    missing_pyq_topics = sorted(t for t in written_topics if pyq_by_topic[t] < 1)

    print("\n=== COMPILATION SUMMARY ===")
    print(f"Total Cards: {len(clean_cards)} (deduped {card_dups})")
    print(f"  CA Cards: {len(ca_cards)}")
    print(f"  Topics with >=4 cards: {len(all_topics) - len(missing_card_topics)} / {len(all_topics)}")
    if missing_card_topics:
        print(f"  Under-covered card topics (<4): {[(t, card_by_topic[t]) for t in missing_card_topics]}")
    print(f"Total PYQs: {len(clean_pyqs)} (deduped {pyq_dups})")
    print(f"  By paper: {dict(sorted(pyq_by_paper.items()))}")
    print(f"  Written topics with >=1 PYQ: {len(written_topics) - len(missing_pyq_topics)} / {len(written_topics)}")
    if missing_pyq_topics:
        print(f"  Missing PYQ topics: {missing_pyq_topics}")

    assert not missing_card_topics, f"Some topics have <4 cards: {missing_card_topics}"
    assert not missing_pyq_topics, f"Some written topics have 0 PYQs: {missing_pyq_topics}"
    assert len(clean_cards) >= 420, f"Expected >= 420 cards, got {len(clean_cards)}"
    assert len(ca_cards) >= 45, f"Expected >= 45 CA cards, got {len(ca_cards)}"
    assert pyq_by_paper["paper_1"] >= 100, f"Expected >= 100 Paper I PYQs, got {pyq_by_paper['paper_1']}"
    assert pyq_by_paper["paper_2"] >= 100, f"Expected >= 100 Paper II PYQs, got {pyq_by_paper['paper_2']}"
    assert pyq_by_paper["paper_3"] >= 200, f"Expected >= 200 Paper III PYQs, got {pyq_by_paper['paper_3']}"

    CARDS_OUT.write_text(json.dumps(clean_cards, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    PYQS_OUT.write_text(json.dumps(clean_pyqs, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\nWrote {CARDS_OUT} ({len(clean_cards)} cards) and {PYQS_OUT} ({len(clean_pyqs)} pyqs).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
