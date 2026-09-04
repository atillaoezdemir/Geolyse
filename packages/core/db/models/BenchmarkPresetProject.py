from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, JSON, String, Text
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from packages.core.db.models.Base import BaseModel

if TYPE_CHECKING:
    from packages.core.db.models.BenchmarkPreset import BenchmarkPreset
    from packages.core.db.models.Project import Project


class BenchmarkPresetProject(BaseModel):
    __tablename__ = "benchmark_preset_projects"

    preset_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), ForeignKey("benchmark_presets.id", ondelete="CASCADE"), nullable=False, index=True)
    project_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    role: Mapped[str] = mapped_column(String(50), nullable=False, default="competitor")
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    website_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    sitemap_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    allowed_hosts: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    include_path_prefixes: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    exclude_path_prefixes: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    max_urls: Mapped[int | None] = mapped_column(Integer, nullable=True)
    max_depth: Mapped[int | None] = mapped_column(Integer, nullable=True)
    max_pdfs: Mapped[int | None] = mapped_column(Integer, nullable=True)

    preset: Mapped[BenchmarkPreset] = relationship("BenchmarkPreset", back_populates="projects")
    project: Mapped[Project] = relationship("Project", lazy="joined")
