from __future__ import annotations

from typing import TYPE_CHECKING
from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from packages.core.db.models.Base import BaseModel

if TYPE_CHECKING:
    from packages.core.db.models.BenchmarkClusterProject import BenchmarkClusterProject
    from packages.core.db.models.BenchmarkPageMatch import BenchmarkPageMatch


class BenchmarkCluster(BaseModel):
    __tablename__ = "benchmark_clusters"

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    preset_key: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    discipline: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        default="informatik",
    )

    projects: Mapped[list[BenchmarkClusterProject]] = relationship(
        "BenchmarkClusterProject",
        back_populates="cluster",
        cascade="all, delete-orphan",
        order_by="BenchmarkClusterProject.sort_order.asc()",
    )

    page_matches: Mapped[list[BenchmarkPageMatch]] = relationship(
        "BenchmarkPageMatch",
        back_populates="cluster",
        cascade="all, delete-orphan",
    )
