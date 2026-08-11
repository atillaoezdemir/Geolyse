from __future__ import annotations

import os
from dataclasses import dataclass


def _read_bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class AuthSettings:
    jwt_secret: str
    jwt_algorithm: str
    jwt_issuer: str
    jwt_audience: str
    access_token_minutes: int
    refresh_token_days: int
    refresh_cookie_name: str
    refresh_cookie_secure: bool


def get_auth_settings() -> AuthSettings:
    secret = os.getenv("AUTH_JWT_SECRET", "")
    if len(secret.encode()) < 32:
        raise RuntimeError("AUTH_JWT_SECRET must contain at least 32 bytes.")

    algorithm = os.getenv("AUTH_JWT_ALGORITHM", "HS256")
    if algorithm != "HS256":
        raise RuntimeError("Only AUTH_JWT_ALGORITHM=HS256 is supported.")

    access_token_minutes = int(os.getenv("AUTH_ACCESS_TOKEN_MINUTES", "15"))
    refresh_token_days = int(os.getenv("AUTH_REFRESH_TOKEN_DAYS", "14"))
    if access_token_minutes <= 0 or refresh_token_days <= 0:
        raise RuntimeError("Authentication token lifetimes must be positive.")

    return AuthSettings(
        jwt_secret=secret,
        jwt_algorithm=algorithm,
        jwt_issuer=os.getenv("AUTH_JWT_ISSUER", "project-geolyse"),
        jwt_audience=os.getenv("AUTH_JWT_AUDIENCE", "project-geolyse-api"),
        access_token_minutes=access_token_minutes,
        refresh_token_days=refresh_token_days,
        refresh_cookie_name=os.getenv("AUTH_REFRESH_COOKIE_NAME", "geolyse_refresh"),
        refresh_cookie_secure=_read_bool("AUTH_REFRESH_COOKIE_SECURE", False),
    )
