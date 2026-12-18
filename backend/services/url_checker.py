from __future__ import annotations

import html
import ipaddress
import re
import socket
from datetime import datetime, timezone
from typing import Any
from urllib.parse import urljoin, urlparse

try:
    import httpx
except ImportError:  # pragma: no cover - defensive guard for minimal serverless runtimes
    httpx = None  # type: ignore[assignment]

USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)

_BLOCKED_HOST_SUFFIXES = (".local", ".internal", ".localhost", ".localdomain")
_MAX_HTML_BYTES = 65536
_MAX_REDIRECT_HOPS = 4


def _is_disallowed_ip(ip_str: str) -> bool:
    try:
        ip_obj = ipaddress.ip_address(ip_str)
    except ValueError:
        return True
    return bool(
        ip_obj.is_private
        or ip_obj.is_loopback
        or ip_obj.is_link_local
        or ip_obj.is_multicast
        or ip_obj.is_reserved
        or ip_obj.is_unspecified
    )


def validate_public_http_url(raw_url: str, *, resolve_dns: bool = True) -> str:
    """Validate that a URL is an http(s) public address (SSRF-safe)."""
    url = (raw_url or "").strip()
    if not url:
        raise ValueError("URL cannot be empty.")
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise ValueError("Only http:// and https:// URLs are allowed.")
    host = (parsed.hostname or "").strip().lower().rstrip(".")
    if not host:
        raise ValueError("URL must contain a valid hostname.")
    if host == "localhost" or any(host.endswith(suf) for suf in _BLOCKED_HOST_SUFFIXES):
        raise ValueError("Private or local hostnames are not permitted.")

    # Direct IP literal check
    try:
        ipaddress.ip_address(host)
    except ValueError:
        is_literal_ip = False
    else:
        is_literal_ip = True

    if is_literal_ip:
        if _is_disallowed_ip(host):
            raise ValueError("Private, loopback, or link-local IP addresses are not permitted.")
        return url

    if resolve_dns:
        try:
            infos = socket.getaddrinfo(host, None)
        except socket.gaierror:
            # DNS resolution may fail offline or for non-existent domain; allow caller to handle cleanly
            return url
        for info in infos:
            sockaddr = info[4]
            if sockaddr and _is_disallowed_ip(str(sockaddr[0])):
                raise ValueError("Target hostname resolves to a private or loopback IP address.")
    return url


def detect_resource_type(url: str, content_type: str = "") -> str:
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    path = (parsed.path or "").lower()
    query = (parsed.query or "").lower()
    ctype = (content_type or "").lower()

    if "youtube.com" in host or "youtu.be" in host:
        if "list=" in query and ("/playlist" in path or "watch" not in path):
            return "youtube_playlist"
        if "youtu.be" in host or "/watch" in path or "/shorts/" in path or "/live/" in path:
            return "youtube_video"
        if path.startswith("/@") or path.startswith("/channel/") or path.startswith("/c/"):
            return "youtube_channel"
        return "youtube_channel"

    if "reddit.com" in host or "redd.it" in host:
        return "community_thread"

    if host.endswith(".gov.in") or host.endswith(".nic.in") or host.endswith(".gov"):
        return "official_portal"

    if "indiabix.com" in host or "gcfglobal.org" in host or "khanacademy.org" in host:
        return "practice_portal"

    if path.endswith(".pdf") or "application/pdf" in ctype:
        return "article_pdf"

    return "article_pdf"


def _extract_html_meta(snippet: str) -> tuple[str | None, str | None]:
    og_title = re.search(
        r'<meta[^>]+property=["\']og:title["\'][^>]+content=["\']([^"\']+)["\']',
        snippet,
        re.I,
    ) or re.search(
        r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:title["\']',
        snippet,
        re.I,
    )
    title_tag = re.search(r"<title[^>]*>(.*?)</title>", snippet, re.I | re.S)
    raw_title = (
        og_title.group(1) if og_title else (title_tag.group(1) if title_tag else None)
    )
    title = (
        re.sub(r"\s+", " ", html.unescape(raw_title)).strip()[:280]
        if raw_title
        else None
    )

    og_site = re.search(
        r'<meta[^>]+property=["\']og:site_name["\'][^>]+content=["\']([^"\']+)["\']',
        snippet,
        re.I,
    ) or re.search(
        r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:site_name["\']',
        snippet,
        re.I,
    )
    author = (
        re.sub(r"\s+", " ", html.unescape(og_site.group(1))).strip()[:180]
        if og_site
        else None
    )
    return title or None, author or None


def check_resource_url(raw_url: str, timeout: float = 6.0) -> dict[str, Any]:
    """Safely check a public URL for reachability and extract title/author metadata."""
    url = validate_public_http_url(raw_url, resolve_dns=True)
    detected_type = detect_resource_type(url)
    today_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    if httpx is None:
        return {
            "url": url,
            "reachable": False,
            "http_status": None,
            "detected_type": detected_type,
            "suggested_title": None,
            "suggested_author": None,
            "verified_meta": None,
            "note": "HTTP verification client is unavailable in this runtime — you can still save manually.",
        }

    headers = {"User-Agent": USER_AGENT, "Accept-Language": "en-US,en;q=0.9"}

    # Fast, authoritative check for YouTube videos & playlists via official oEmbed
    if detected_type in ("youtube_video", "youtube_playlist"):
        try:
            with httpx.Client(timeout=timeout, follow_redirects=False, headers=headers) as client:
                r = client.get(
                    "https://www.youtube.com/oembed",
                    params={"url": url, "format": "json"},
                )
            if r.status_code == 200:
                data = r.json()
                title = str(data.get("title") or "").strip()[:280] or None
                author = str(data.get("author_name") or "").strip()[:180] or None
                return {
                    "url": url,
                    "reachable": True,
                    "http_status": 200,
                    "detected_type": detected_type,
                    "suggested_title": title,
                    "suggested_author": author,
                    "verified_meta": {
                        "checked_at": today_iso,
                        "method": "youtube_oembed",
                        "http_status": 200,
                        "resolved_title": title or "",
                        "resolved_author": author or "",
                    },
                    "note": "Verified live public YouTube resource via YouTube oEmbed.",
                }
            return {
                "url": url,
                "reachable": False,
                "http_status": r.status_code,
                "detected_type": detected_type,
                "suggested_title": None,
                "suggested_author": None,
                "verified_meta": None,
                "note": (
                    f"YouTube returned HTTP {r.status_code} (video/playlist may be private, "
                    "embed-restricted, or unavailable). You can still save manually if you verified it."
                ),
            }
        except Exception:
            return {
                "url": url,
                "reachable": False,
                "http_status": None,
                "detected_type": detected_type,
                "suggested_title": None,
                "suggested_author": None,
                "verified_meta": None,
                "note": "Could not reach YouTube right now (offline or timed out). You can still save manually.",
            }

    # Manual SSRF-checked redirect loop for general URLs & YouTube channels
    current_url = url
    try:
        with httpx.Client(timeout=timeout, follow_redirects=False, headers=headers) as client:
            resp: httpx.Response | None = None
            body_chunks: list[bytes] = []
            for _ in range(_MAX_REDIRECT_HOPS + 1):
                validate_public_http_url(current_url, resolve_dns=True)
                with client.stream("GET", current_url) as r:
                    if r.status_code in (301, 302, 303, 307, 308) and r.headers.get("location"):
                        next_url = urljoin(current_url, r.headers["location"])
                        validate_public_http_url(next_url, resolve_dns=True)
                        current_url = next_url
                        continue
                    resp = r
                    total_bytes = 0
                    for chunk in r.iter_bytes():
                        body_chunks.append(chunk)
                        total_bytes += len(chunk)
                        if total_bytes >= _MAX_HTML_BYTES:
                            break
                    break

            if resp is None:
                return {
                    "url": url,
                    "reachable": False,
                    "http_status": None,
                    "detected_type": detected_type,
                    "suggested_title": None,
                    "suggested_author": None,
                    "verified_meta": None,
                    "note": "Too many redirects. You can still save this resource manually.",
                }

            ctype = resp.headers.get("content-type", "")
            detected_type = detect_resource_type(current_url, ctype)
            raw_bytes = b"".join(body_chunks)
            snippet = raw_bytes.decode("utf-8", errors="ignore")
            title, author = (
                _extract_html_meta(snippet)
                if "pdf" not in ctype.lower()
                else (None, None)
            )
            if not author:
                author = (urlparse(current_url).hostname or "").replace("www.", "") or None

            title_lower = (title or "").lower()
            is_soft_404 = "404 not found" in title_lower or title_lower == "just a moment..."
            reachable = 200 <= resp.status_code < 400 and not is_soft_404

            verified_meta = (
                {
                    "checked_at": today_iso,
                    "method": "http_get",
                    "http_status": resp.status_code,
                    "resolved_title": title or "",
                    "resolved_author": author or "",
                }
                if reachable
                else None
            )
            note = (
                f"Verified live link (HTTP {resp.status_code})."
                if reachable
                else f"Server responded with HTTP {resp.status_code} (may block automated checks) — you can still save manually."
            )
            return {
                "url": url,
                "reachable": reachable,
                "http_status": resp.status_code,
                "detected_type": detected_type,
                "suggested_title": title if reachable else None,
                "suggested_author": author if reachable else None,
                "verified_meta": verified_meta,
                "note": note,
            }
    except ValueError:
        raise
    except Exception:
        return {
            "url": url,
            "reachable": False,
            "http_status": None,
            "detected_type": detected_type,
            "suggested_title": None,
            "suggested_author": None,
            "verified_meta": None,
            "note": "Could not verify automatically (network error, timeout, or site blocks bots) — you can still save manually.",
        }
