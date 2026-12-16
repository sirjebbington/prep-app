from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request, Response

from backend.schemas import LoginIn, RoleOut
from backend.security import (
    check_pin,
    clear_login_failures,
    clear_session_cookie,
    client_ip,
    is_rate_limited,
    record_login_failure,
    require_user,
    set_session_cookie,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=RoleOut)
def login(payload: LoginIn, request: Request, response: Response) -> RoleOut:
    ip = client_ip(request)
    if is_rate_limited(ip):
        raise HTTPException(
            status_code=429,
            detail="Too many failed PIN attempts. Please wait 15 minutes before retrying.",
        )

    role = check_pin(payload.pin.strip())
    if role is None:
        record_login_failure(ip)
        raise HTTPException(status_code=401, detail="Invalid PIN")

    clear_login_failures(ip)
    set_session_cookie(response, role)
    return RoleOut(role=role)  # type: ignore[arg-type]


@router.post("/logout")
def logout(response: Response) -> dict[str, bool]:
    clear_session_cookie(response)
    return {"ok": True}


@router.get("/me", response_model=RoleOut)
def me(role: str = Depends(require_user)) -> RoleOut:
    return RoleOut(role=role)  # type: ignore[arg-type]
