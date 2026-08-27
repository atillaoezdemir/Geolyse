from __future__ import annotations

import enum
from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import (
    DateTime,
    Enum as SqlEnum,
    Float,
    ForeignKey,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from packages.core.db.models.Base import BaseModel

if TYPE_CHECKING:
    from packages.core.db.models.PageSignal import PageSignal
    from packages.core.db.models.URL import URL
    from packages.core.db.models.URLContentSnapshot import URLContentSnapshot


class PageAuditRunStatus(str, enum.Enum):
    COMPLETED = "completed"
    FAILED = "failed"


class PageAuditRun(BaseModel):
    """One rule-based audit of one content snapshot.

    The audit is deterministic, so a snapshot needs auditing only once per audit version.
    The unique constraint below is what makes re-running the stage cheap.
    """

    __tablename__ = "page_audit_runs"

    __table_args__ = (
        UniqueConstraint(
            "url_content_snapshot_id",
            "audit_version",
            name="uq_page_audit_runs_snapshot_version",
        ),
    )

    url_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("urls.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    url_content_snapshot_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("url_content_snapshots.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    pipeline_run_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("pipeline_runs.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    status: Mapped[PageAuditRunStatus] = mapped_column(
        SqlEnum(
            PageAuditRunStatus,
            name="page_audit_run_status_enum",
            native_enum=False,
            values_callable=lambda enum_cls: [member.value for member in enum_cls],
        ),
        nullable=False,
        default=PageAuditRunStatus.COMPLETED,
    )
    audit_version: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    declared_language: Mapped[str | None] = mapped_column(String(32), nullable=True)
    detected_language: Mapped[str | None] = mapped_column(String(32), nullable=True)
    language_confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    failure_summary: Mapped[str | None] = mapped_column(Text, nullable=True)

    url: Mapped[URL] = relationship("URL")
    content_snapshot: Mapped[URLContentSnapshot] = relationship("URLContentSnapshot")
    signals: Mapped[list[PageSignal]] = relationship(
        "PageSignal",
        back_populates="audit_run",
        cascade="all, delete-orphan",
    )
