from __future__ import annotations

import os
from functools import lru_cache
from typing import Optional

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


DEFAULT_LEARNER_PIN = "123456"
DEFAULT_ADMIN_PIN = "999999"
DEFAULT_SESSION_SECRET = "dev-insecure-change-me"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "backend/.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    DATABASE_URL: str = "sqlite:///./local_dev.db"
    LEARNER_PIN: str = DEFAULT_LEARNER_PIN
    ADMIN_PIN: str = DEFAULT_ADMIN_PIN
    SESSION_SECRET: str = DEFAULT_SESSION_SECRET
    APP_TZ: str = "Asia/Kolkata"
    COOKIE_SECURE: Optional[bool] = None
    AUTO_INIT_DB: Optional[bool] = None
    SERVE_FRONTEND: bool = False

    @model_validator(mode="after")
    def _resolve_defaults_and_validate(self) -> "Settings":
        is_vercel = bool(os.getenv("VERCEL"))
        if self.COOKIE_SECURE is None:
            self.COOKIE_SECURE = is_vercel
        if self.AUTO_INIT_DB is None:
            self.AUTO_INIT_DB = self.DATABASE_URL.startswith("sqlite")

        if is_vercel:
            missing: list[str] = []
            if not self.SESSION_SECRET or self.SESSION_SECRET == DEFAULT_SESSION_SECRET:
                missing.append("SESSION_SECRET")
            if not self.LEARNER_PIN or self.LEARNER_PIN == DEFAULT_LEARNER_PIN:
                missing.append("LEARNER_PIN")
            if not self.ADMIN_PIN or self.ADMIN_PIN == DEFAULT_ADMIN_PIN:
                missing.append("ADMIN_PIN")
            if missing:
                raise RuntimeError(
                    "Refusing to start on Vercel with unset or default security secrets: "
                    + ", ".join(missing)
                    + ". Set them in your Vercel Project Environment Variables."
                )
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
