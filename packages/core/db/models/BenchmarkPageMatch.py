from __future__ import annotations

import uuid
from typing import TYPE_CHECKING
from sqlalchemy import ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from packages.core.db.models.Base import BaseModel

if TYPE_CHECKING:
    from packages.core.db.models.BenchmarkCluster import BenchmarkCluster
    from packages.core.db.models.URL import URL


class BenchmarkPageMatch(BaseModel):
    __tablename__ = "benchmark_page_matches"

    cluster_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("benchmark_clusters.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    primary_page_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("urls.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    competitor_page_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("urls.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    match_type: Mapped[str] = mapped_column(
        String(50),
        default="auto_content_type",
        nullable=False,
    )

    notes: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    cluster: Mapped[BenchmarkCluster] = relationship(
        "BenchmarkCluster",
        back_populates="page_matches",
    )

    primary_page: Mapped[URL] = relationship(
        "URL",
        foreign_keys=[primary_page_id],
        lazy="joined",
    )

    competitor_page: Mapped[URL] = relationship(
        "URL",
        foreign_keys=[competitor_page_id],
        lazy="joined",
    )
