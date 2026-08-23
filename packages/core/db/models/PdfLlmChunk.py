from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import ForeignKey, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from packages.core.db.models.Base import BaseModel

if TYPE_CHECKING:
    from packages.core.db.models.PdfContentSnapshot import PdfContentSnapshot


class PdfLlmChunk(BaseModel):
    """An immutable, page-aware input unit derived from one PDF snapshot."""

    __tablename__ = "pdf_llm_chunks"
    __table_args__ = (
        UniqueConstraint(
            "pdf_content_snapshot_id",
            "content_hash",
            name="uq_pdf_llm_chunks_snapshot_hash",
        ),
    )

    pdf_content_snapshot_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("pdf_content_snapshots.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    sequence_number: Mapped[int] = mapped_column(Integer, nullable=False)
    page_start: Mapped[int] = mapped_column(Integer, nullable=False)
    page_end: Mapped[int] = mapped_column(Integer, nullable=False)
    markdown_content: Mapped[str] = mapped_column(Text, nullable=False)
    content_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    estimated_input_tokens: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    extraction_notes: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)

    pdf_content_snapshot: Mapped[PdfContentSnapshot] = relationship(
        "PdfContentSnapshot",
        back_populates="llm_chunks",
    )
