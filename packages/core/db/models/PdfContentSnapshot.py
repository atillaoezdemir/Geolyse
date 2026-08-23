from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from packages.core.db.models.Base import BaseModel

if TYPE_CHECKING:
    from packages.core.db.models.PdfDocument import PdfDocument
    from packages.core.db.models.PdfContentSnapshotPage import PdfContentSnapshotPage
    from packages.core.db.models.PdfLlmChunk import PdfLlmChunk


class PdfContentSnapshot(BaseModel):
    __tablename__ = "pdf_content_snapshots"

    __table_args__ = (
        UniqueConstraint(
            "pdf_document_id",
            "content_hash",
            "extractor_version",
            name="uq_pdf_content_snapshots_document_hash_extractor",
        ),
    )

    pdf_document_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("pdf_documents.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    content_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)
    markdown_content: Mapped[str | None] = mapped_column(Text, nullable=True)
    text_content: Mapped[str | None] = mapped_column(Text, nullable=True)
    title: Mapped[str | None] = mapped_column(Text, nullable=True)
    file_name: Mapped[str | None] = mapped_column(String(512), nullable=True)
    pdf_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    page_count: Mapped[int | None] = mapped_column(Integer, nullable=True)
    confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    pages_needing_ocr: Mapped[list[int]] = mapped_column(JSON, nullable=False, default=list)
    pages_ocr_processed: Mapped[list[int]] = mapped_column(JSON, nullable=False, default=list)
    pages_with_tables: Mapped[list[int]] = mapped_column(JSON, nullable=False, default=list)
    pages_with_columns: Mapped[list[int]] = mapped_column(JSON, nullable=False, default=list)
    is_complex_layout: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    has_encoding_issues: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    final_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    status_code: Mapped[int | None] = mapped_column(Integer, nullable=True)
    content_type: Mapped[str | None] = mapped_column(String(255), nullable=True)
    content_length: Mapped[int | None] = mapped_column(Integer, nullable=True)
    extractor_version: Mapped[str] = mapped_column(String(100), nullable=False)
    is_complete: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    fetched_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    pdf_document: Mapped[PdfDocument] = relationship("PdfDocument", back_populates="content_snapshots")
    pages: Mapped[list[PdfContentSnapshotPage]] = relationship(
        "PdfContentSnapshotPage",
        back_populates="pdf_content_snapshot",
        cascade="all, delete-orphan",
    )
    llm_chunks: Mapped[list[PdfLlmChunk]] = relationship(
        "PdfLlmChunk",
        back_populates="pdf_content_snapshot",
        cascade="all, delete-orphan",
    )
