from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy import Float, ForeignKey, JSON, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from packages.core.db.models.Base import BaseModel


class LLMStepResult(BaseModel):
    __tablename__ = "llm_step_results"

    __table_args__ = (
        UniqueConstraint(
            "step_run_id",
            name="uq_llm_step_results_step_run_id",
        ),
    )

    step_run_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("llm_step_runs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    payload: Mapped[dict[str, Any]] = mapped_column(
        JSON,
        nullable=False,
        default=dict,
    )

    score: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    summary: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    structured_output: Mapped[dict[str, Any] | None] = mapped_column(
        JSON,
        nullable=True,
    )
