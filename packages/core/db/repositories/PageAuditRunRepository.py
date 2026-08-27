from __future__ import annotations

from uuid import UUID

from sqlalchemy import Select, delete, select
from sqlalchemy.orm import Session

from packages.core.db.models.PageAuditRun import PageAuditRun
from packages.core.db.repositories.BaseRepository import BaseRepository


class PageAuditRunRepository(BaseRepository[PageAuditRun]):
    @staticmethod
    def find_by_id(session: Session, entity_id: UUID) -> PageAuditRun | None:
        return session.get(PageAuditRun, entity_id)

    @staticmethod
    def find_audited_snapshot_ids(
        session: Session,
        *,
        snapshot_ids: list[UUID],
        audit_version: str,
    ) -> set[UUID]:
        """Snapshots that already carry an audit of this version, in one query."""
        if not snapshot_ids:
            return set()
        stmt: Select[tuple[UUID]] = (
            select(PageAuditRun.url_content_snapshot_id)
            .where(PageAuditRun.url_content_snapshot_id.in_(snapshot_ids))
            .where(PageAuditRun.audit_version == audit_version)
        )
        return set(session.scalars(stmt).all())

    @staticmethod
    def delete_for_snapshots(
        session: Session,
        *,
        snapshot_ids: list[UUID],
        audit_version: str,
    ) -> None:
        """Clear previous audits so a forced re-run does not collide with its own history."""
        if not snapshot_ids:
            return
        session.execute(
            delete(PageAuditRun)
            .where(PageAuditRun.url_content_snapshot_id.in_(snapshot_ids))
            .where(PageAuditRun.audit_version == audit_version)
        )

    @staticmethod
    def find_latest_by_url_id(
        session: Session,
        url_id: UUID,
    ) -> PageAuditRun | None:
        stmt: Select[tuple[PageAuditRun]] = (
            select(PageAuditRun)
            .where(PageAuditRun.url_id == url_id)
            .order_by(PageAuditRun.created_at.desc())
            .limit(1)
        )
        return session.scalar(stmt)
