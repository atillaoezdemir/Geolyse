from __future__ import annotations

import enum
from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import DateTime, Enum as SqlEnum, ForeignKey, JSON, String
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from packages.core.db.models.Base import BaseModel


class LLMStepRunStatus(str, enum.Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    NOT_CONFIGURED = "not_configured"


class LLMStepRunMode(str, enum.Enum):
    AGGREGATE = "aggregate"
    PER_PAGE = "per_page"


class LLMStepRun(BaseModel):
    __tablename__ = "llm_step_runs"

    project_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    criterion_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("llm_criteria.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    status: Mapped[LLMStepRunStatus] = mapped_column(
        SqlEnum(
            LLMStepRunStatus,
            name="llm_step_run_status_enum",
            native_enum=False,
            values_callable=lambda enum_cls: [member.value for member in enum_cls],
        ),
        nullable=False,
        default=LLMStepRunStatus.PENDING,
    )

    provider: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        default="gemini",
    )

    mode: Mapped[LLMStepRunMode] = mapped_column(
        SqlEnum(
            LLMStepRunMode,
            name="llm_step_run_mode_enum",
            native_enum=False,
            values_callable=lambda enum_cls: [member.value for member in enum_cls],
        ),
        nullable=False,
        default=LLMStepRunMode.AGGREGATE,
    )

    parent_step_run_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("llm_step_runs.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )

    page_url: Mapped[str | None] = mapped_column(
        String(2048),
        nullable=True,
    )

    resolved_context: Mapped[dict[str, Any]] = mapped_column(
        JSON,
        nullable=False,
        default=dict,
    )

    error_message: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )

    finished_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
