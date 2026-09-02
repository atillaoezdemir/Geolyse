from __future__ import annotations

import enum
from datetime import datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import DateTime, Enum as SqlEnum, ForeignKey, Integer, JSON, LargeBinary, Numeric, String, Text
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from packages.core.db.models.Base import BaseModel


class FormalReportLanguage(str, enum.Enum):
    EN = "en"
    DE = "de"


class FormalReportStatus(str, enum.Enum):
    QUEUED = "queued"
    GENERATING = "generating"
    COMPLETED = "completed"
    FAILED = "failed"


class FormalReport(BaseModel):
    """Immutable formal-report artifact generated from one completed analysis run."""

    __tablename__ = "formal_reports"

    project_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    source_pipeline_run_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("pipeline_runs.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    generation_pipeline_run_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("pipeline_runs.id", ondelete="RESTRICT"), nullable=False, unique=True
    )
    language: Mapped[FormalReportLanguage] = mapped_column(
        SqlEnum(FormalReportLanguage, name="formal_report_language_enum", native_enum=False,
                values_callable=lambda enum_cls: [member.value for member in enum_cls]),
        nullable=False,
    )
    status: Mapped[FormalReportStatus] = mapped_column(
        SqlEnum(FormalReportStatus, name="formal_report_status_enum", native_enum=False,
                values_callable=lambda enum_cls: [member.value for member in enum_cls]),
        nullable=False,
        default=FormalReportStatus.QUEUED,
        index=True,
    )
    document_number: Mapped[str] = mapped_column(String(80), nullable=False, unique=True)
    archive_version: Mapped[int] = mapped_column(Integer, nullable=False)
    source_snapshot: Mapped[dict[str, object]] = mapped_column(JSON, nullable=False, default=dict)
    narrative: Mapped[dict[str, object]] = mapped_column(JSON, nullable=False, default=dict)
    file_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    pdf_content: Mapped[bytes | None] = mapped_column(LargeBinary, nullable=True)
    pdf_sha256: Mapped[str | None] = mapped_column(String(64), nullable=True)
    generated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    provider: Mapped[str | None] = mapped_column(String(100), nullable=True)
    model: Mapped[str | None] = mapped_column(String(100), nullable=True)
    input_tokens: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    output_tokens: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    thinking_tokens: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    total_tokens: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    estimated_cost: Mapped[Decimal | None] = mapped_column(Numeric(14, 6), nullable=True)
    cost_currency: Mapped[str | None] = mapped_column(String(3), nullable=True)
