from __future__ import annotations

import enum
from typing import TYPE_CHECKING, Any
from uuid import UUID

from sqlalchemy import (
    Enum as SqlEnum,
    Float,
    ForeignKey,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from packages.core.db.models.Base import BaseModel

if TYPE_CHECKING:
    from packages.core.db.models.PageAuditRun import PageAuditRun


class PageSignalStatus(str, enum.Enum):
    VALID = "valid"
    MISSING = "missing"
    NOT_APPLICABLE = "not_applicable"


class PageSignal(BaseModel):
    """One finding of one detector within an audit run.

    `instance_key` separates repeated findings of the same check (for example one signal per
    hreflang relation); single-result checks use `default`. `fingerprint` identifies the finding
    by content so two runs of the same page can be compared without diffing every column.
    """

    __tablename__ = "page_signals"

    __table_args__ = (
        UniqueConstraint(
            "audit_run_id",
            "signal_key",
            "instance_key",
            name="uq_page_signals_run_key_instance",
        ),
    )

    audit_run_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("page_audit_runs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    signal_key: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    instance_key: Mapped[str] = mapped_column(String(255), nullable=False, default="default")
    status: Mapped[PageSignalStatus] = mapped_column(
        SqlEnum(
            PageSignalStatus,
            name="page_signal_status_enum",
            native_enum=False,
            values_callable=lambda enum_cls: [member.value for member in enum_cls],
        ),
        nullable=False,
        index=True,
    )
    detector: Mapped[str] = mapped_column(String(100), nullable=False)
    detector_version: Mapped[str] = mapped_column(String(32), nullable=False)
    source: Mapped[str | None] = mapped_column(String(100), nullable=True)
    confidence: Mapped[float] = mapped_column(Float, nullable=False, default=1.0)
    evidence_type: Mapped[str | None] = mapped_column(String(100), nullable=True)
    evidence_path: Mapped[str | None] = mapped_column(String(512), nullable=True)
    evidence_excerpt: Mapped[str | None] = mapped_column(Text, nullable=True)
    details: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    fingerprint: Mapped[str] = mapped_column(String(64), nullable=False, index=True)

    audit_run: Mapped[PageAuditRun] = relationship("PageAuditRun", back_populates="signals")
