#!/usr/bin/env python3
"""Verify every URL and syllabus mapping in seeds/opsc_aso_resources.json over live HTTP / YouTube oEmbed."""

from __future__ import annotations

import asyncio
import html
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import httpx

REPO_ROOT = Path(__file__).resolve().parent.parent
EXAM_SEED_PATH = REPO_ROOT / "seeds" / "opsc_aso.json"
RESOURCES_PATH = REPO_ROOT / "seeds" / "opsc_aso_resources.json"

USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)


def _flatten_syllabus(nodes: list[dict[str, Any]], parent: str | None = None) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for n in nodes:
        nid = str(n["id"])
        out[nid] = {
            "id": nid,
            "level": str(n["level"]),
            "parent": parent,
            "title": str(n["title"]),
        }
        for ch in n.get("children") or []:
            out.update(_flatten_syllabus([ch], parent=nid))
    return out


def _extract_title(text: str) -> str:
    og = re.search(
        r'<meta[^>]+property=["\']og:title["\'][^>]+content=["\']([^"\']+)["\']',
        text,
        re.I,
    ) or re.search(
        r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:title["\']',
        text,
        re.I,
    )
    if og:
        return re.sub(r"\s+", " ", html.unescape(og.group(1))).strip()[:200]
    m = re.search(r"<title[^>]*>(.*?)</title>", text, re.I | re.S)
    if m:
        return re.sub(r"\s+", " ", html.unescape(m.group(1))).strip()[:200]
    return ""


async def _verify_one(
    client: httpx.AsyncClient,
    sem: asyncio.Semaphore,
    url: str,
    today_iso: str,
) -> tuple[str, bool, dict[str, Any] | None, str]:
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    path = (parsed.path or "").lower()
    query = (parsed.query or "").lower()
    is_yt_oembed = ("youtube.com" in host or "youtu.be" in host) and (
        "/watch" in path or "/playlist" in path or "youtu.be" in host
    )

    async with sem:
        try:
            if is_yt_oembed:
                r = await client.get(
                    "https://www.youtube.com/oembed",
                    params={"url": url, "format": "json"},
                )
                if r.status_code == 200:
                    data = r.json()
                    meta = {
                        "checked_at": today_iso,
                        "method": "youtube_oembed",
                        "http_status": 200,
                        "resolved_title": str(data.get("title") or "").strip()[:200],
                        "resolved_author": str(data.get("author_name") or "").strip()[:120],
                    }
                    return url, True, meta, f"OEMBED 200 | {meta['resolved_title'][:70]}"
                return url, False, None, f"OEMBED {r.status_code}"

            r = await client.get(url)
            title = _extract_title(r.text[:65536])
            t_low = title.lower()
            soft_404 = "404 not found" in t_low or t_low == "just a moment..."
            ok = 200 <= r.status_code < 400 and not soft_404
            meta = (
                {
                    "checked_at": today_iso,
                    "method": "http_get",
                    "http_status": r.status_code,
                    "resolved_title": title,
                    "resolved_author": host.replace("www.", ""),
                }
                if ok
                else None
            )
            return url, ok, meta, f"HTTP {r.status_code} | {title[:70]}"
        except Exception as exc:
            return url, False, None, f"ERR {type(exc).__name__}: {exc}"


async def main() -> int:
    exam_seed = json.loads(EXAM_SEED_PATH.read_text(encoding="utf-8"))
    nodes = _flatten_syllabus(exam_seed["syllabus"])
    resources: list[dict[str, Any]] = json.loads(RESOURCES_PATH.read_text(encoding="utf-8"))

    # 1. Validate syllabus references and deduplication
    unknown: list[str] = []
    seen_keys: set[tuple[str, str, str]] = set()
    dupes: list[str] = []
    subj_counts: Counter[str] = Counter()

    for res in resources:
        nid = str(res["node_id"])
        if nid not in nodes:
            unknown.append(nid)
            continue
        key = (nid, str(res["resource_type"]), str(res.get("url") or res["title"]).strip().lower())
        if key in seen_keys:
            dupes.append(f"{nid}:{res['title']}")
        seen_keys.add(key)

        cur = nodes[nid]
        if cur["level"] == "subject":
            subj_counts[cur["id"]] += 1
        elif cur["level"] == "topic" and cur["parent"]:
            subj_counts[cur["parent"]] += 1

    if unknown:
        print(f"FAIL: unknown node_id(s): {unknown}", file=sys.stderr)
        return 1
    if dupes:
        print(f"FAIL: duplicate resources: {dupes}", file=sys.stderr)
        return 1

    all_subjects = [n["id"] for n in nodes.values() if n["level"] == "subject"]
    under_covered = [s for s in all_subjects if subj_counts[s] < 3]
    if under_covered:
        print(f"FAIL: subjects with <3 resources: {under_covered}", file=sys.stderr)
        return 1

    # 2. Verify every unique URL concurrently over live HTTP / YouTube oEmbed
    unique_urls = sorted({str(r["url"]) for r in resources if r.get("url")})
    today_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    sem = asyncio.Semaphore(10)
    headers = {"User-Agent": USER_AGENT, "Accept-Language": "en-US,en;q=0.9"}

    results: dict[str, tuple[bool, dict[str, Any] | None, str]] = {}
    async with httpx.AsyncClient(
        follow_redirects=True, timeout=15.0, headers=headers, verify=False
    ) as client:
        tasks = [_verify_one(client, sem, u, today_iso) for u in unique_urls]
        for url, ok, meta, info in await asyncio.gather(*tasks):
            results[url] = (ok, meta, info)

    failures: list[str] = []
    for u in unique_urls:
        ok, _meta, info = results[u]
        status = "OK  " if ok else "FAIL"
        print(f"[{status}] {u} -> {info}")
        if not ok:
            failures.append(f"{u} ({info})")

    if failures:
        print(f"\nFAILED: {len(failures)} / {len(unique_urls)} URLs failed verification!", file=sys.stderr)
        return 1

    # 3. Write machine-verified metadata back into seeds/opsc_aso_resources.json
    for res in resources:
        u = res.get("url")
        if u:
            ok, meta, _ = results[str(u)]
            res["is_verified"] = ok
            res["verified_meta"] = meta
        else:
            res["is_verified"] = True
            res["verified_meta"] = {
                "checked_at": today_iso,
                "method": "standard_textbook_reference",
                "http_status": None,
                "resolved_title": res["title"],
                "resolved_author": res["author_or_source"],
            }

    RESOURCES_PATH.write_text(
        json.dumps(resources, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    by_level = defaultdict(int)
    for r in resources:
        by_level[nodes[r["node_id"]]["level"]] += 1

    print(
        f"\nSUCCESS: Verified {len(unique_urls)}/{len(unique_urls)} live URLs across "
        f"{len(resources)} curated resources covering all {len(all_subjects)}/{len(all_subjects)} subjects "
        f"(paper={by_level['paper']}, subject={by_level['subject']}, topic={by_level['topic']})."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
