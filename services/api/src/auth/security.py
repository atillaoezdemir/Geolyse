from __future__ import annotations

import hashlib
from datetime import datetime, timedelta, timezone
from typing import Any
from uuid import UUID, uuid4

import jwt
from jwt.exceptions import InvalidTokenError
from pwdlib import PasswordHash

from services.api.src.auth.config import AuthSettings


password_hash = PasswordHash.recommended()
_DUMMY_PASSWORD_HASH = password_hash.hash("geolyse-invalid-user-password")


class TokenValidationError(ValueError):
    pass


def hash_password(password: str) -> str:
    if len(password) < 12:
        raise ValueError("Password must contain at least 12 characters.")
    if len(password) > 1024:
        raise ValueError("Password must contain at most 1024 characters.")
    return password_hash.hash(password)


def verify_password(password: str, stored_hash: str | None) -> bool:
    if len(password) > 1024:
        return False
    candidate_hash = stored_hash or _DUMMY_PASSWORD_HASH
    try:
        is_valid = password_hash.verify(password, candidate_hash)
    except Exception:
        return False
    return stored_hash is not None and is_valid


def hash_jti(jti: str) -> str:
    return hashlib.sha256(jti.encode()).hexdigest()


def create_token(
    *,
    admin_user_id: UUID,
    session_id: UUID,
    token_version: int,
    token_type: str,
    lifetime: timedelta,
    settings: AuthSettings,
    now: datetime | None = None,
) -> tuple[str, str, datetime]:
    issued_at = now or datetime.now(timezone.utc)
    expires_at = issued_at + lifetime
    jti = str(uuid4())
    payload = {
        "sub": str(admin_user_id),
        "type": token_type,
        "sid": str(session_id),
        "jti": jti,
        "ver": token_version,
        "iss": settings.jwt_issuer,
        "aud": settings.jwt_audience,
        "iat": issued_at,
        "nbf": issued_at,
        "exp": expires_at,
    }
    token = jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)
    return token, jti, expires_at


def decode_token(token: str, expected_type: str, settings: AuthSettings) -> dict[str, Any]:
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm],
            audience=settings.jwt_audience,
            issuer=settings.jwt_issuer,
            options={
                "require": ["sub", "type", "sid", "jti", "ver", "iat", "nbf", "exp"],
            },
        )
    except InvalidTokenError as exc:
        raise TokenValidationError("Invalid token.") from exc

    if payload.get("type") != expected_type:
        raise TokenValidationError("Unexpected token type.")
    if not isinstance(payload.get("ver"), int) or payload["ver"] < 1:
        raise TokenValidationError("Invalid token version.")
    if not isinstance(payload.get("jti"), str) or not payload["jti"]:
        raise TokenValidationError("Invalid token identifier.")

    try:
        UUID(payload["sub"])
        UUID(payload["sid"])
    except (KeyError, TypeError, ValueError) as exc:
        raise TokenValidationError("Invalid token identifiers.") from exc

    return payload
