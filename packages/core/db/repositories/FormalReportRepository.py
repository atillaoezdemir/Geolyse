from __future__ import annotations

from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session, defer

from packages.core.db.models.FormalReport import FormalReport


class FormalReportRepository:
    @staticmethod
    def find_by_id(session: Session, report_id: UUID) -> FormalReport | None:
        return session.scalar(select(FormalReport).where(FormalReport.id == report_id))

    @staticmethod
    def find_by_project(session: Session, project_id: UUID) -> list[FormalReport]:
        return list(
            session.scalars(
                select(FormalReport)
                .options(
                    defer(FormalReport.pdf_content),
                    defer(FormalReport.source_snapshot),
                    defer(FormalReport.narrative),
                )
                .where(FormalReport.project_id == project_id)
                .order_by(FormalReport.created_at.desc())
            ).all()
        )

    @staticmethod
    def next_archive_version(session: Session, project_id: UUID) -> int:
        latest = session.scalar(
            select(func.max(FormalReport.archive_version)).where(FormalReport.project_id == project_id)
        )
        return int(latest or 0) + 1
