from __future__ import annotations

import hashlib
import hmac
import time
from collections import defaultdict
from typing import Any, Callable, Optional

from fastapi import Depends, HTTPException, Request, Response
from fastapi.responses import JSONResponse
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from backend.config import get_settings

SESSION_COOKIE_NAME = "prep_session"
SESSION_MAX_AGE = 30 * 86400
CSRF_HEADER_NAME = "X-Requested-With"
CSRF_HEADER_VALUE = "prep-app"

_RATE_LIMIT_WINDOW_SEC = 15 * 60
_RATE_LIMIT_MAX_FAILURES = 10
_login_failures: dict[str, list[float]] = defaultdict(list)


def _sha256_bytes(value: str) -> bytes:
    return hashlib.sha256(value.encode("utf-8")).digest()


def check_pin(pin: str) -> Optional[str]:
    settings = get_settings()
    candidate = _sha256_bytes(pin)
    is_admin = hmac.compare_digest(candidate, _sha256_bytes(settings.ADMIN_PIN))
    is_learner = hmac.compare_digest(candidate, _sha256_bytes(settings.LEARNER_PIN))
    if is_admin:
        return "admin"
    if is_learner:
        return "learner"
    return None


def _serializer() -> URLSafeTimedSerializer:
    return URLSafeTimedSerializer(get_settings().SESSION_SECRET, salt="prep-session")


def create_session_token(role: str) -> str:
    return _serializer().dumps({"role": role})


def verify_session_token(token: str) -> Optional[dict[str, Any]]:
    try:
        data = _serializer().loads(token, max_age=SESSION_MAX_AGE)
    except (BadSignature, SignatureExpired):
        return None
    if not isinstance(data, dict) or data.get("role") not in ("learner", "admin"):
        return None
    return data


def set_session_cookie(response: Response, role: str) -> None:
    token = create_session_token(role)
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=token,
        max_age=SESSION_MAX_AGE,
        httponly=True,
        samesite="lax",
        secure=bool(get_settings().COOKIE_SECURE),
        path="/",
    )


def clear_session_cookie(response: Response) -> None:
    response.delete_cookie(
        key=SESSION_COOKIE_NAME,
        httponly=True,
        samesite="lax",
        secure=bool(get_settings().COOKIE_SECURE),
        path="/",
    )


def client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    if request.client and request.client.host:
        return request.client.host
    return "unknown"


def is_rate_limited(ip: str) -> bool:
    now = time.monotonic()
    cutoff = now - _RATE_LIMIT_WINDOW_SEC
    recent = [ts for ts in _login_failures.get(ip, []) if ts >= cutoff]
    _login_failures[ip] = recent
    return len(recent) >= _RATE_LIMIT_MAX_FAILURES


def record_login_failure(ip: str) -> None:
    now = time.monotonic()
    cutoff = now - _RATE_LIMIT_WINDOW_SEC
    recent = [ts for ts in _login_failures.get(ip, []) if ts >= cutoff]
    recent.append(now)
    _login_failures[ip] = recent


def clear_login_failures(ip: str) -> None:
    _login_failures.pop(ip, None)


def reset_rate_limiter() -> None:
    _login_failures.clear()


def require_user(request: Request) -> str:
    token = request.cookies.get(SESSION_COOKIE_NAME)
    if not token:
        raise HTTPException(status_code=401, detail="Authentication required")
    data = verify_session_token(token)
    if not data:
        raise HTTPException(status_code=401, detail="Invalid or expired session")
    return str(data["role"])


def require_admin(role: str = Depends(require_user)) -> str:
    if role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return role


async def csrf_middleware(request: Request, call_next: Callable[..., Any]) -> Response:
    path = request.url.path
    if (
        path.startswith("/api/")
        and request.method not in ("GET", "HEAD", "OPTIONS")
        and path != "/api/auth/login"
    ):
        if request.headers.get(CSRF_HEADER_NAME) != CSRF_HEADER_VALUE:
            return JSONResponse(
                status_code=403,
                content={"detail": f"Missing or invalid {CSRF_HEADER_NAME} header"},
            )
    return await call_next(request)
