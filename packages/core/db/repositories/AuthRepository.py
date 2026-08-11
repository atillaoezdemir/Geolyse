from __future__ import annotations

from datetime import datetime
from uuid import UUID

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from packages.core.db.models.AdminUser import AdminUser
from packages.core.db.models.AuthSession import AuthSession


class AuthRepository:
    @staticmethod
    def find_admin_by_id(session: Session, admin_user_id: UUID) -> AdminUser | None:
        return session.get(AdminUser, admin_user_id)

    @staticmethod
    def find_admin_by_username(session: Session, username: str) -> AdminUser | None:
        stmt: Select[tuple[AdminUser]] = select(AdminUser).where(
            AdminUser.username == username,
        )
        return session.scalar(stmt)

    @staticmethod
    def find_single_admin(session: Session) -> AdminUser | None:
        stmt: Select[tuple[AdminUser]] = select(AdminUser).where(
            AdminUser.singleton_key == 1,
        )
        return session.scalar(stmt)

    @staticmethod
    def find_session_by_id(session: Session, auth_session_id: UUID) -> AuthSession | None:
        return session.get(AuthSession, auth_session_id)

    @staticmethod
    def revoke_all_sessions(
        session: Session,
        admin_user_id: UUID,
        revoked_at: datetime,
    ) -> None:
        stmt: Select[tuple[AuthSession]] = select(AuthSession).where(
            AuthSession.admin_user_id == admin_user_id,
            AuthSession.revoked_at.is_(None),
        )
        for auth_session in session.scalars(stmt):
            auth_session.revoked_at = revoked_at
