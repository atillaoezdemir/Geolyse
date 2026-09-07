from __future__ import annotations

import enum
from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import Index, DateTime, Enum as SqlEnum, ForeignKey, Integer, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from packages.core.db.models.Base import BaseModel

if TYPE_CHECKING:
    from packages.core.db.models.PdfContentSnapshot import PdfContentSnapshot
    from packages.core.db.models.PdfDocumentSource import PdfDocumentSource
    from packages.core.db.models.Project import Project


class PdfDocumentStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    PARSED = "parsed"
    OCR_PENDING = "ocr_pending"
    OCR_PROCESSING = "ocr_processing"
    FAILED = "failed"


class PdfDocument(BaseModel):
    __tablename__ = "pdf_documents"

    __table_args__ = (
        UniqueConstraint(
            "project_id",
            "pdf_url",
            name="uq_pdf_documents_project_id_pdf_url",
        ),
        # Supports claiming the next document to process for a project.
        Index(
            "ix_pdf_documents_project_status_processing",
            "project_id",
            "status",
            "processing_started_at",
        ),
        Index(
            "ix_pdf_documents_project_limit_membership",
            "project_id",
            "is_within_project_limit",
        ),
    )

    project_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    pdf_url: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[PdfDocumentStatus] = mapped_column(
        SqlEnum(
            PdfDocumentStatus,
            name="pdf_document_status_enum",
            native_enum=False,
            values_callable=lambda enum_cls: [member.value for member in enum_cls],
        ),
        nullable=False,
        default=PdfDocumentStatus.PENDING,
    )
    retry_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    # A project keeps a bounded PDF library. Documents outside this limit are retained
    # for traceability, but must not enter extraction, LLM evaluation, or scoring.
    is_within_project_limit: Mapped[bool] = mapped_column(nullable=False, default=True)
    error: Mapped[str | None] = mapped_column(Text, nullable=True)
    last_checked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    processing_started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    next_retry_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    project: Mapped[Project] = relationship("Project")
    sources: Mapped[list[PdfDocumentSource]] = relationship(
        "PdfDocumentSource",
        back_populates="pdf_document",
        cascade="all, delete-orphan",
    )
    content_snapshots: Mapped[list[PdfContentSnapshot]] = relationship(
        "PdfContentSnapshot",
        back_populates="pdf_document",
        cascade="all, delete-orphan",
    )
