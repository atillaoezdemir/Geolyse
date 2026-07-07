from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from packages.core.db.models.Base import BaseModel

if TYPE_CHECKING:
    from packages.core.db.models.Project import Project
    from packages.core.db.models.URL import URL


class PdfDocument(BaseModel):
    __tablename__ = "pdf_documents"

    __table_args__ = (
        UniqueConstraint(
            "project_id",
            "pdf_url",
            name="uq_pdf_documents_project_id_pdf_url",
        ),
    )

    project_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    source_page_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("urls.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    source_page_url: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    pdf_url: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    file_name: Mapped[str | None] = mapped_column(
        String(512),
        nullable=True,
    )

    anchor_text: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    status_code: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    content_type: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    content_length: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    content_hash: Mapped[str | None] = mapped_column(
        String(64),
        nullable=True,
    )

    title: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    extracted_text: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    first_500_words: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    error: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    fetched_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    project: Mapped[Project] = relationship(
        "Project",
    )

    source_page: Mapped[URL | None] = relationship(
        "URL",
        back_populates="pdf_documents",
    )
