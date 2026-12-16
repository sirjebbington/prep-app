from __future__ import annotations

import hashlib
import re
from datetime import date, datetime, time, timezone
from typing import Any
from zoneinfo import ZoneInfo

from backend.config import get_settings

CLOZE_DETECT_RE = re.compile(r"\{\{c\d+::")
CLOZE_RE = re.compile(r"\{\{c(\d+)::(.*?)(?:::(.*?))?\}\}", re.DOTALL)
_WS_RE = re.compile(r"\s+")


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def get_app_tz() -> ZoneInfo:
    return ZoneInfo(get_settings().APP_TZ)


def today_local(now: datetime | None = None) -> date:
    ref = now if now is not None else now_utc()
    if ref.tzinfo is None:
        ref = ref.replace(tzinfo=timezone.utc)
    return ref.astimezone(get_app_tz()).date()


def local_day_start_utc(d: date | None = None) -> datetime:
    target = d if d is not None else today_local()
    return datetime.combine(target, time.min, tzinfo=get_app_tz()).astimezone(timezone.utc)


def _normalize_text(val: str) -> str:
    return _WS_RE.sub(" ", val.strip()).lower()


def _flatten_parts(part: Any) -> list[str]:
    if part is None:
        return [""]
    if isinstance(part, (list, tuple)):
        out: list[str] = []
        for item in part:
            out.extend(_flatten_parts(item))
        return out
    return [_normalize_text(str(part))]


def content_hash(*parts: Any) -> str:
    normalized: list[str] = []
    for p in parts:
        normalized.extend(_flatten_parts(p))
    joined = "|".join(normalized)
    return hashlib.sha256(joined.encode("utf-8")).hexdigest()


def has_cloze(text: str) -> bool:
    return bool(CLOZE_DETECT_RE.search(text or ""))


def cloze_render(text: str, reveal: bool = False) -> str:
    if not text:
        return ""

    def _replace(match: re.Match[str]) -> str:
        answer = match.group(2)
        hint = match.group(3)
        if reveal:
            return answer
        if hint is not None and hint.strip():
            return f"[{hint.strip()}]"
        return "[...]"

    return CLOZE_RE.sub(_replace, text)
