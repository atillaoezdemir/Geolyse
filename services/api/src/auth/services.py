from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

from sqlalchemy.orm import Session

from packages.core.db.models.AdminUser import AdminUser
from packages.core.db.models.AuthSession import AuthSession
from packages.core.db.repositories.AuthRepository import AuthRepository
from services.api.src.auth.config import AuthSettings
from services.api.src.auth.security import (
    TokenValidationError,
    create_token,
    decode_token,
    hash_jti,
    hash_password,
    verify_password,
)


class AuthenticationError(ValueError):
    pass


class PasswordChangeError(ValueError):
    pass


@dataclass(frozen=True)
class IssuedTokens:
    access_token: str
    access_expires_in: int
    refresh_token: str
    refresh_expires_at: datetime


def login(
    session: Session,
    username: str,
    password: str,
    settings: AuthSettings,
) -> IssuedTokens:
    admin_user = AuthRepository.find_admin_by_username(session, username.strip())
    stored_hash = admin_user.password_hash if admin_user is not None else None
    if not verify_password(password, stored_hash) or admin_user is None or not admin_user.is_active:
        raise AuthenticationError("Incorrect username or password.")

    auth_session = AuthSession(
        id=uuid4(),
        admin_user_id=admin_user.id,
        refresh_jti_hash="pending",
        expires_at=datetime.now(timezone.utc),
    )
    session.add(auth_session)
    tokens = _issue_tokens(admin_user, auth_session.id, settings)
    auth_session.refresh_jti_hash = hash_jti(_refresh_jti(tokens.refresh_token, settings))
    auth_session.expires_at = tokens.refresh_expires_at
    session.flush()
    return tokens


def refresh(session: Session, refresh_token: str, settings: AuthSettings) -> IssuedTokens:
    try:
        payload = decode_token(refresh_token, "refresh", settings)
        admin_user_id = UUID(payload["sub"])
        auth_session_id = UUID(payload["sid"])
    except (TokenValidationError, TypeError, ValueError) as exc:
        raise AuthenticationError("Invalid refresh token.") from exc

    admin_user = AuthRepository.find_admin_by_id(session, admin_user_id)
    auth_session = AuthRepository.find_session_by_id(session, auth_session_id)
    now = datetime.now(timezone.utc)
    if (
        admin_user is None
        or not admin_user.is_active
        or admin_user.token_version != payload["ver"]
        or auth_session is None
        or auth_session.admin_user_id != admin_user.id
        or auth_session.revoked_at is not None
        or _is_expired(auth_session.expires_at, now)
    ):
        raise AuthenticationError("Invalid refresh token.")

    if auth_session.refresh_jti_hash != hash_jti(payload["jti"]):
        auth_session.revoked_at = now
        session.commit()
        raise AuthenticationError("Refresh token reuse detected.")

    tokens = _issue_tokens(admin_user, auth_session.id, settings, now=now)
    auth_session.refresh_jti_hash = hash_jti(_refresh_jti(tokens.refresh_token, settings))
    auth_session.expires_at = tokens.refresh_expires_at
    auth_session.last_used_at = now
    return tokens


def logout(session: Session, refresh_token: str, settings: AuthSettings) -> None:
    try:
        payload = decode_token(refresh_token, "refresh", settings)
        auth_session = AuthRepository.find_session_by_id(session, UUID(payload["sid"]))
    except (TokenValidationError, TypeError, ValueError):
        return

    if auth_session is not None and auth_session.revoked_at is None:
        auth_session.revoked_at = datetime.now(timezone.utc)


def update_profile(
    session: Session,
    admin_user: AdminUser,
    *,
    username: str | None = None,
    email: str | None = None,
    first_name: str | None = None,
    last_name: str | None = None,
) -> AdminUser:
    if username is not None:
        admin_user.username = username.strip()
    if email is not None:
        admin_user.email = email.strip().casefold()
    if first_name is not None:
        admin_user.first_name = first_name.strip() or None
    if last_name is not None:
        admin_user.last_name = last_name.strip() or None
    session.flush()
    return admin_user


def change_password(
    session: Session,
    admin_user: AdminUser,
    *,
    current_password: str,
    new_password: str,
) -> None:
    if not verify_password(current_password, admin_user.password_hash):
        raise PasswordChangeError("Current password is incorrect.")
    if verify_password(new_password, admin_user.password_hash):
        raise PasswordChangeError("New password must be different from the current password.")

    admin_user.password_hash = hash_password(new_password)
    admin_user.token_version += 1
    AuthRepository.revoke_all_sessions(
        session,
        admin_user.id,
        datetime.now(timezone.utc),
    )
    session.flush()


def _issue_tokens(
    admin_user: AdminUser,
    auth_session_id: UUID,
    settings: AuthSettings,
    now: datetime | None = None,
) -> IssuedTokens:
    access_lifetime = timedelta(minutes=settings.access_token_minutes)
    refresh_lifetime = timedelta(days=settings.refresh_token_days)
    access_token, _, _ = create_token(
        admin_user_id=admin_user.id,
        session_id=auth_session_id,
        token_version=admin_user.token_version,
        token_type="access",
        lifetime=access_lifetime,
        settings=settings,
        now=now,
    )
    refresh_token, _, refresh_expires_at = create_token(
        admin_user_id=admin_user.id,
        session_id=auth_session_id,
        token_version=admin_user.token_version,
        token_type="refresh",
        lifetime=refresh_lifetime,
        settings=settings,
        now=now,
    )
    return IssuedTokens(
        access_token=access_token,
        access_expires_in=int(access_lifetime.total_seconds()),
        refresh_token=refresh_token,
        refresh_expires_at=refresh_expires_at,
    )


def _refresh_jti(token: str, settings: AuthSettings) -> str:
    return str(decode_token(token, "refresh", settings)["jti"])


def _is_expired(expires_at: datetime, now: datetime) -> bool:
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    return expires_at <= now
