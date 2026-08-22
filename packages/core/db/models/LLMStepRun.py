from __future__ import annotations

import enum
from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from sqlalchemy import DateTime, Enum as SqlEnum, ForeignKey, Integer, JSON, Numeric, String, Text
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from packages.core.db.models.Base import BaseModel


class LLMStepRunStatus(str, enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    PARSE_FAILED = "parse_failed"
    FAILED = "failed"
    NOT_CONFIGURED = "not_configured"


class LLMStepRunMode(str, enum.Enum):
    AGGREGATE = "aggregate"
    PER_PAGE = "per_page"


class LLMStepRun(BaseModel):
    """Execution state for both upstream aggregate and GEO page-level LLM steps."""

    __tablename__ = "llm_step_runs"

    project_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    pipeline_run_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True), ForeignKey("pipeline_runs.id", ondelete="SET NULL"), nullable=True, index=True)
    criterion_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True), ForeignKey("llm_criteria.id", ondelete="RESTRICT"), nullable=True, index=True)
    page_evaluation_run_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True), ForeignKey("llm_page_evaluation_runs.id", ondelete="CASCADE"), nullable=True, index=True)
    url_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True), ForeignKey("urls.id", ondelete="CASCADE"), nullable=True, index=True)
    content_type_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True), ForeignKey("llm_content_types.id", ondelete="SET NULL"), nullable=True, index=True)
    step_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True), ForeignKey("llm_criterion_steps.id", ondelete="CASCADE"), nullable=True, index=True)
    parent_step_run_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True), ForeignKey("llm_step_runs.id", ondelete="CASCADE"), nullable=True, index=True)
    status: Mapped[LLMStepRunStatus] = mapped_column(SqlEnum(LLMStepRunStatus, name="llm_step_run_status_enum", native_enum=False, values_callable=lambda enum_cls: [member.value for member in enum_cls]), nullable=False, default=LLMStepRunStatus.PENDING)
    provider: Mapped[str] = mapped_column(String(100), nullable=False, default="gemini")
    model: Mapped[str | None] = mapped_column(String(100), nullable=True)
    mode: Mapped[LLMStepRunMode] = mapped_column(SqlEnum(LLMStepRunMode, name="llm_step_run_mode_enum", native_enum=False, values_callable=lambda enum_cls: [member.value for member in enum_cls]), nullable=False, default=LLMStepRunMode.AGGREGATE)
    page_url: Mapped[str | None] = mapped_column(String(2048), nullable=True)
    step_code: Mapped[str | None] = mapped_column(String(100), nullable=True)
    resolved_context: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    input_payload: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    prompt_template: Mapped[str | None] = mapped_column(Text, nullable=True)
    rendered_prompt: Mapped[str | None] = mapped_column(Text, nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    input_tokens: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    output_tokens: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    total_tokens: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    estimated_cost: Mapped[Decimal | None] = mapped_column(Numeric(14, 6), nullable=True)
    cost_currency: Mapped[str | None] = mapped_column(String(3), nullable=True)
