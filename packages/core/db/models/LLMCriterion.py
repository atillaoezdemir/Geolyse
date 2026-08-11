from __future__ import annotations

from typing import Any

from sqlalchemy import Boolean, Float, Integer, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from packages.core.db.models.Base import BaseModel


class LLMCriterion(BaseModel):
    """A criterion shared by the legacy and page-level GEO LLM flows."""

    __tablename__ = "llm_criteria"
    __table_args__ = (UniqueConstraint("code", name="uq_llm_criteria_code"),)

    code: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    required_input_keys: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    expected_output_schema: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    # Deprecated for aggregation. Independent criteria intentionally have no weight.
    weight: Mapped[float | None] = mapped_column(Float, nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
