from __future__ import annotations

from collections.abc import Generator
from datetime import datetime, timezone
from uuid import UUID

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from infra.db.session import get_session
from packages.core.db.models.AdminUser import AdminUser
from packages.core.db.repositories.AuthRepository import AuthRepository
from services.api.src.auth.config import get_auth_settings
from services.api.src.auth.security import TokenValidationError, decode_token


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_db_session() -> Generator[Session, None, None]:
    with get_session() as session:
        yield session


def unauthorized() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_current_admin(
    token: str = Depends(oauth2_scheme),
    session: Session = Depends(get_db_session),
) -> AdminUser:
    try:
        payload = decode_token(token, "access", get_auth_settings())
        admin_user_id = UUID(payload["sub"])
        auth_session_id = UUID(payload["sid"])
    except (TokenValidationError, TypeError, ValueError) as exc:
        raise unauthorized() from exc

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
        raise unauthorized()

    return admin_user


def _is_expired(expires_at: datetime, now: datetime) -> bool:
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    return expires_at <= now
