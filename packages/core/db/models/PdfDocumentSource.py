from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import DateTime, ForeignKey, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from packages.core.db.models.Base import BaseModel

if TYPE_CHECKING:
    from packages.core.db.models.PdfDocument import PdfDocument
    from packages.core.db.models.URL import URL


class PdfDocumentSource(BaseModel):
    __tablename__ = "pdf_document_sources"

    __table_args__ = (
        UniqueConstraint(
            "pdf_document_id",
            "source_page_id",
            name="uq_pdf_document_sources_document_page",
        ),
    )

    pdf_document_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("pdf_documents.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    source_page_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("urls.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    anchor_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    first_seen_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    last_seen_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    pdf_document: Mapped[PdfDocument] = relationship("PdfDocument", back_populates="sources")
    source_page: Mapped[URL] = relationship("URL", back_populates="pdf_document_sources")
