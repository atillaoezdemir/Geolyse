from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from packages.core.db.models.Base import BaseModel

if TYPE_CHECKING:
    from packages.core.db.models.CrawlRun import CrawlRun
    from packages.core.db.models.PageSnapshot import PageSnapshot


class Page(BaseModel):
    __tablename__ = "pages"

    __table_args__ = (
        UniqueConstraint(
            "run_id",
            "url",
            name="uq_pages_run_id_url",
        ),
    )

    run_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("crawl_runs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    url: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    status_code: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    content_type: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    run: Mapped[CrawlRun] = relationship(
        "CrawlRun",
        back_populates="pages",
    )

    snapshots: Mapped[list[PageSnapshot]] = relationship(
        "PageSnapshot",
        back_populates="page",
        cascade="all, delete-orphan",
    )
