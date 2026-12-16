#!/usr/bin/env python3
"""Batch internet ingestion CLI for generating exam flashcards with zero extra AI API billing."""
from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import urllib.parse
from calendar import timegm
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from sqlalchemy import select  # noqa: E402

from backend.db import SessionLocal, init_db  # noqa: E402
from backend.models import Exam, SourceProfile, SyllabusNode  # noqa: E402
from backend.services.ingestion import (  # noqa: E402
    build_prompt,
    ingest_cards,
    parse_ai_output,
    validate_items,
    write_brief,
)

USER_AGENT = "PrepAppIngest/1.0 (personal study tool)"


class _HTMLTextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self._skip_depth = 0
        self._in_title = False
        self.title_parts: list[str] = []
        self.text_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        if t in ("script", "style", "noscript"):
            self._skip_depth += 1
        elif t == "title":
            self._in_title = True

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t in ("script", "style", "noscript") and self._skip_depth > 0:
            self._skip_depth -= 1
        elif t == "title":
            self._in_title = False

    def handle_data(self, data: str) -> None:
        if self._skip_depth > 0:
            return
        if self._in_title:
            self.title_parts.append(data)
        self.text_parts.append(data)


def strip_html(raw: str) -> tuple[str, str]:
    parser = _HTMLTextExtractor()
    parser.feed(raw or "")
    title = re.sub(r"\s+", " ", " ".join(parser.title_parts)).strip()
    body = re.sub(r"\s+", " ", " ".join(parser.text_parts)).strip()
    return title, body


def _google_news_rss_url(query: str) -> str:
    q = urllib.parse.quote_plus(query.strip())
    return f"https://news.google.com/rss/search?q={q}&hl=en-IN&gl=IN&ceid=IN:en"


def fetch_articles(
    sources: list[SourceProfile],
    days: int,
    max_items: int,
) -> list[dict[str, Any]]:
    try:
        import feedparser
        import httpx
    except ImportError as exc:
        raise RuntimeError(
            "feedparser and httpx are required for fetching sources. "
            "Install with: pip install -r scripts/requirements.txt"
        ) from exc

    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    seen_urls: set[str] = set()
    articles: list[dict[str, Any]] = []

    with httpx.Client(
        timeout=15.0,
        follow_redirects=True,
        headers={"User-Agent": USER_AGENT},
    ) as client:
        for src in sources:
            if len(articles) >= max_items:
                break
            url = (
                _google_news_rss_url(src.url_or_query)
                if src.source_type == "search_query"
                else src.url_or_query
            )
            try:
                resp = client.get(url)
                resp.raise_for_status()
            except Exception as exc:
                print(f"[warn] Failed to fetch '{src.name}' ({url}): {exc}", file=sys.stderr)
                continue

            if src.source_type == "webpage":
                title, body = strip_html(resp.text)
                if not body:
                    continue
                if url in seen_urls:
                    continue
                seen_urls.add(url)
                now_dt = datetime.now(timezone.utc)
                articles.append(
                    {
                        "title": title or src.name,
                        "published_date": now_dt.strftime("%Y-%m-%d"),
                        "event_month": now_dt.strftime("%Y-%m"),
                        "source_url": url,
                        "default_topic_id": src.default_topic_id or "",
                        "summary": body[:1200],
                        "is_current_affairs": src.is_current_affairs,
                    }
                )
                continue

            parsed = feedparser.parse(resp.text)
            for entry in parsed.entries:
                if len(articles) >= max_items:
                    break
                link = str(getattr(entry, "link", "") or "").strip()
                if not link or link in seen_urls:
                    continue

                pub_struct = getattr(entry, "published_parsed", None) or getattr(
                    entry, "updated_parsed", None
                )
                if pub_struct is not None:
                    pub_dt = datetime.fromtimestamp(timegm(pub_struct), tz=timezone.utc)
                    if pub_dt < cutoff:
                        continue
                else:
                    pub_dt = datetime.now(timezone.utc)

                raw_summary = getattr(entry, "summary", "") or getattr(entry, "description", "") or ""
                _, clean_summary = strip_html(str(raw_summary))
                title = re.sub(r"\s+", " ", str(getattr(entry, "title", "") or "")).strip()
                if not title:
                    continue

                seen_urls.add(link)
                articles.append(
                    {
                        "title": title,
                        "published_date": pub_dt.strftime("%Y-%m-%d"),
                        "event_month": pub_dt.strftime("%Y-%m"),
                        "source_url": link,
                        "default_topic_id": src.default_topic_id or "",
                        "summary": (clean_summary or title)[:1200],
                        "is_current_affairs": src.is_current_affairs,
                    }
                )

    return articles


def _invoke_claude_cli(prompt: str) -> str:
    if not shutil.which("claude"):
        raise RuntimeError(
            "Local 'claude' CLI not found on PATH. Install Claude Code CLI or use --provider brief."
        )
    proc = subprocess.run(
        ["claude", "-p"],
        input=prompt,
        text=True,
        capture_output=True,
        timeout=300,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"claude -p failed (exit {proc.returncode}): {proc.stderr.strip()}")
    return proc.stdout


def _invoke_cmd(ai_cmd: str, prompt: str) -> str:
    parts = shlex.split(ai_cmd)
    if not parts:
        raise RuntimeError("--ai-cmd cannot be empty")
    proc = subprocess.run(
        parts,
        input=prompt,
        text=True,
        capture_output=True,
        timeout=300,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Command failed (exit {proc.returncode}): {proc.stderr.strip()}")
    return proc.stdout


def _invoke_gemini_api(prompt: str) -> str:
    import httpx

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY environment variable is not set")
    model = os.getenv("GEMINI_MODEL", "gemini-2.0-flash").strip()
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    resp = httpx.post(
        url,
        params={"key": api_key},
        json={
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseMimeType": "application/json"},
        },
        timeout=120.0,
    )
    resp.raise_for_status()
    data = resp.json()
    return str(data["candidates"][0]["content"]["parts"][0]["text"])


def _invoke_openai_api(prompt: str) -> str:
    import httpx

    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY environment variable is not set")
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip()
    resp = httpx.post(
        "https://api.openai.com/v1/chat/completions",
        headers={"Authorization": f"Bearer {api_key}"},
        json={
            "model": model,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": "Return ONLY valid JSON matching {\"cards\": [...]}."},
                {"role": "user", "content": prompt},
            ],
        },
        timeout=120.0,
    )
    resp.raise_for_status()
    data = resp.json()
    return str(data["choices"][0]["message"]["content"])


def _run_provider(provider: str, prompt: str, ai_cmd: str | None) -> str:
    if provider == "claude-cli":
        return _invoke_claude_cli(prompt)
    if provider == "cmd":
        if not ai_cmd:
            raise RuntimeError("--ai-cmd is required when using --provider cmd")
        return _invoke_cmd(ai_cmd, prompt)
    if provider == "gemini-api":
        return _invoke_gemini_api(prompt)
    if provider == "openai-api":
        return _invoke_openai_api(prompt)
    raise ValueError(f"Unsupported provider: {provider}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Batch ingest exam flashcards from web sources or JSON.")
    parser.add_argument("--exam", required=True, help="Target exam slug (e.g. opsc-aso)")
    parser.add_argument("--days", type=int, default=14, help="Include feed items from last N days")
    parser.add_argument(
        "--provider",
        choices=("claude-cli", "cmd", "brief", "gemini-api", "openai-api"),
        default="brief",
        help="AI generation provider (default: brief — zero billing)",
    )
    parser.add_argument("--ai-cmd", default=None, help="Custom shell command for --provider cmd")
    parser.add_argument(
        "--auto-publish",
        action="store_true",
        help="Publish ingested cards immediately instead of staging in pending_review",
    )
    parser.add_argument(
        "--import-json",
        default=None,
        help="Import pre-generated AI JSON file directly instead of fetching feeds",
    )
    parser.add_argument("--max-items", type=int, default=40, help="Maximum fetched articles")
    parser.add_argument("--batch-size", type=int, default=8, help="Articles per AI prompt batch")
    parser.add_argument("--dry-run", action="store_true", help="Validate without writing to DB")
    args = parser.parse_args(argv)

    init_db()
    with SessionLocal() as db:
        exam = db.get(Exam, args.exam)
        if exam is None:
            print(f"Exam '{args.exam}' not found. Run python -m backend.cli init-db --seed first.", file=sys.stderr)
            return 1

        if args.import_json:
            json_path = Path(args.import_json)
            if not json_path.exists():
                print(f"File not found: {json_path}", file=sys.stderr)
                return 1
            raw_text = json_path.read_text(encoding="utf-8")
            items = parse_ai_output(raw_text)
            if args.dry_run:
                valid, errors = validate_items(items)
                print(
                    json.dumps(
                        {
                            "dry_run": True,
                            "valid": len(valid),
                            "invalid": len(errors),
                            "errors": errors,
                        },
                        indent=2,
                    )
                )
                return 0
            report = ingest_cards(db, exam.id, items, auto_publish=args.auto_publish)
            print(json.dumps(report, indent=2))
            return 0

        sources = list(
            db.execute(
                select(SourceProfile).where(
                    SourceProfile.exam_id == exam.id,
                    SourceProfile.enabled.is_(True),
                )
            )
            .scalars()
            .all()
        )
        if not sources:
            print(f"No enabled source_profiles found for exam '{exam.id}'.", file=sys.stderr)
            return 1

        topics = list(
            db.execute(select(SyllabusNode).where(SyllabusNode.exam_id == exam.id)).scalars().all()
        )
        print(f"Fetching up to {args.max_items} articles from {len(sources)} source(s) (last {args.days} days)...")
        articles = fetch_articles(sources, days=args.days, max_items=args.max_items)
        print(f"Fetched {len(articles)} unique article(s).")
        if not articles:
            print("No articles fetched; exiting cleanly.")
            return 0

        if args.provider == "brief":
            stamp = datetime.now().strftime("%Y%m%d")
            brief_path = REPO_ROOT / "staging" / f"brief_{exam.id}_{stamp}.md"
            write_brief(brief_path, exam, topics, articles)
            print(f"Wrote brief to: {brief_path}")
            print("Paste the brief into your preferred AI chat, save its JSON reply to staging/output.json, then run:")
            print(f"  python scripts/ingest.py --exam {exam.id} --import-json staging/output.json")
            return 0

        generated_items: list[dict[str, Any]] = []
        for start in range(0, len(articles), max(1, args.batch_size)):
            batch = articles[start : start + args.batch_size]
            prompt = build_prompt(exam, topics, batch)
            print(f"Generating cards for batch {start // args.batch_size + 1} ({len(batch)} articles)...")
            try:
                raw_out = _run_provider(args.provider, prompt, args.ai_cmd)
                cards_batch = parse_ai_output(raw_out)
                generated_items.extend(cards_batch)
            except Exception as exc:
                print(f"[warn] Batch failed: {exc}", file=sys.stderr)

        if args.dry_run:
            valid, errors = validate_items(generated_items)
            print(
                json.dumps(
                    {
                        "dry_run": True,
                        "valid": len(valid),
                        "invalid": len(errors),
                        "errors": errors,
                    },
                    indent=2,
                )
            )
            return 0

        report = ingest_cards(db, exam.id, generated_items, auto_publish=args.auto_publish)
        print(json.dumps(report, indent=2))
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
