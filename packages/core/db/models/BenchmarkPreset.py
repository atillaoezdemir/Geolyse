from __future__ import annotations

from typing import TYPE_CHECKING

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from packages.core.db.models.Base import BaseModel

if TYPE_CHECKING:
    from packages.core.db.models.BenchmarkPresetProject import BenchmarkPresetProject


class BenchmarkPreset(BaseModel):
    """A workspace-shared benchmark template created by a user."""

    __tablename__ = "benchmark_presets"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    discipline: Mapped[str] = mapped_column(String(50), nullable=False)
    category: Mapped[str] = mapped_column(String(100), nullable=False, default="Workspace")

    projects: Mapped[list[BenchmarkPresetProject]] = relationship(
        "BenchmarkPresetProject",
        back_populates="preset",
        cascade="all, delete-orphan",
        order_by="BenchmarkPresetProject.sort_order.asc()",
    )
