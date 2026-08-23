from __future__ import annotations

import enum
from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import (
    DateTime,
    Enum as SqlEnum,
    ForeignKey,
    Integer,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from packages.core.db.models.Base import BaseModel

if TYPE_CHECKING:
    from packages.core.db.models.PdfDocumentSource import PdfDocumentSource
    from packages.core.db.models.Project import Project
    from packages.core.db.models.URLContentSnapshot import URLContentSnapshot


class URLStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    DONE = "done"
    FAILED = "failed"


class URL(BaseModel):
    __tablename__ = "urls"

    __table_args__ = (
        UniqueConstraint(
            "project_id",
            "url",
            name="uq_urls_project_id_url",
        ),
    )

    project_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    url: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    status: Mapped[URLStatus] = mapped_column(
        SqlEnum(
            URLStatus,
            name="url_status_enum",
            native_enum=False,
            values_callable=lambda enum_cls: [member.value for member in enum_cls],
        ),
        nullable=False,
        default=URLStatus.PENDING,
    )

    lastmod: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    last_crawled: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    retry_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )

    error: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    project: Mapped[Project] = relationship(
        "Project",
        back_populates="urls",
    )

    pdf_document_sources: Mapped[list[PdfDocumentSource]] = relationship(
        "PdfDocumentSource",
        back_populates="source_page",
        cascade="all, delete-orphan",
    )

    content_snapshots: Mapped[list[URLContentSnapshot]] = relationship(
        "URLContentSnapshot",
        back_populates="url",
        cascade="all, delete-orphan",
    )
