from __future__ import annotations

from typing import Any

from sqlalchemy import Boolean, JSON, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from packages.core.db.models.Base import BaseModel


class LLMCriterion(BaseModel):
    __tablename__ = "llm_criteria"

    __table_args__ = (
        UniqueConstraint(
            "code",
            name="uq_llm_criteria_code",
        ),
    )

    code: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    description: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    required_input_keys: Mapped[list[str]] = mapped_column(
        JSON,
        nullable=False,
        default=list,
    )

    expected_output_schema: Mapped[dict[str, Any]] = mapped_column(
        JSON,
        nullable=False,
        default=dict,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
    )
