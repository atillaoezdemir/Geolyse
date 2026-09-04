from __future__ import annotations

import uuid
from typing import TYPE_CHECKING
from sqlalchemy import ForeignKey, Integer, JSON, String, Text
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from packages.core.db.models.Base import BaseModel

if TYPE_CHECKING:
    from packages.core.db.models.BenchmarkCluster import BenchmarkCluster
    from packages.core.db.models.Project import Project


class BenchmarkClusterProject(BaseModel):
    __tablename__ = "benchmark_cluster_projects"

    cluster_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("benchmark_clusters.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    project_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    role: Mapped[str] = mapped_column(
        String(50),
        default="competitor",
        nullable=False,
    )

    sort_order: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    # These values intentionally belong to the benchmark membership, not the
    # shared Project. A university can therefore be analysed with a different
    # faculty/path scope in more than one benchmark cluster.
    website_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    sitemap_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    allowed_hosts: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    include_path_prefixes: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    exclude_path_prefixes: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    max_urls: Mapped[int | None] = mapped_column(Integer, nullable=True)
    max_depth: Mapped[int | None] = mapped_column(Integer, nullable=True)
    max_pdfs: Mapped[int | None] = mapped_column(Integer, nullable=True)

    cluster: Mapped[BenchmarkCluster] = relationship(
        "BenchmarkCluster",
        back_populates="projects",
    )

    project: Mapped[Project] = relationship(
        "Project",
        lazy="joined",
    )
