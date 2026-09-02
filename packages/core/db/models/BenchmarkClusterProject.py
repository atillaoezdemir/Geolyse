from __future__ import annotations

import uuid
from typing import TYPE_CHECKING
from sqlalchemy import ForeignKey, Integer, String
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

    cluster: Mapped[BenchmarkCluster] = relationship(
        "BenchmarkCluster",
        back_populates="projects",
    )

    project: Mapped[Project] = relationship(
        "Project",
        lazy="joined",
    )
