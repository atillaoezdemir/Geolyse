from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import Boolean, Float, ForeignKey, Integer, JSON, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from packages.core.db.models.Base import BaseModel

if TYPE_CHECKING:
    from packages.core.db.models.PdfContentSnapshot import PdfContentSnapshot


class PdfContentSnapshotPage(BaseModel):
    __tablename__ = "pdf_content_snapshot_pages"

    __table_args__ = (
        UniqueConstraint(
            "pdf_content_snapshot_id",
            "page_number",
            name="uq_pdf_content_snapshot_pages_snapshot_page",
        ),
    )

    pdf_content_snapshot_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("pdf_content_snapshots.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    page_number: Mapped[int] = mapped_column(Integer, nullable=False)
    source: Mapped[str] = mapped_column(Text, nullable=False)
    raw_markdown: Mapped[str | None] = mapped_column(Text, nullable=True)
    normalized_markdown: Mapped[str | None] = mapped_column(Text, nullable=True)
    text_content: Mapped[str | None] = mapped_column(Text, nullable=True)
    ocr_confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    has_table: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    has_columns: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    normalization_warnings: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)

    pdf_content_snapshot: Mapped[PdfContentSnapshot] = relationship(
        "PdfContentSnapshot",
        back_populates="pages",
    )
