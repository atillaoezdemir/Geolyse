from __future__ import annotations

from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import ForeignKey, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from packages.core.db.models.Base import BaseModel

if TYPE_CHECKING:
    from packages.core.db.models.Page import Page


class PageSnapshot(BaseModel):
    __tablename__ = "page_snapshots"

    __table_args__ = (
        UniqueConstraint(
            "page_id",
            name="uq_page_snapshots_page_id",
        ),
    )

    page_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("pages.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    h1: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    text_content: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    first_500_words: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    page: Mapped[Page] = relationship(
        "Page",
        back_populates="snapshots",
    )
