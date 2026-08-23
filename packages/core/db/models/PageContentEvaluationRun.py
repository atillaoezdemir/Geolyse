from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import DateTime, Float, ForeignKey, JSON, Numeric, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from packages.core.db.models.Base import BaseModel


class PageContentEvaluationRun(BaseModel):
    """Combined HTML and linked-PDF assessment for one canonical URL snapshot."""

    __tablename__ = "page_content_evaluation_runs"
    __table_args__ = (
        UniqueConstraint(
            "url_id",
            "html_evaluation_run_id",
            "input_hash",
            name="uq_page_content_evaluation_inputs",
        ),
    )

    project_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    url_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("urls.id", ondelete="CASCADE"), nullable=False, index=True
    )
    pipeline_run_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("pipeline_runs.id", ondelete="SET NULL"), nullable=True, index=True
    )
    html_evaluation_run_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("llm_page_evaluation_runs.id", ondelete="SET NULL"), nullable=True, index=True
    )
    # JSON preserves one PDF result shared by multiple source pages without duplicating it.
    pdf_evaluation_run_ids: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    input_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="pending")
    provider: Mapped[str] = mapped_column(String(100), nullable=False)
    model: Mapped[str] = mapped_column(String(100), nullable=False)
    prompt_template: Mapped[str] = mapped_column(Text, nullable=False)
    rendered_prompt: Mapped[str | None] = mapped_column(Text, nullable=True)
    raw_response: Mapped[str | None] = mapped_column(Text, nullable=True)
    result_payload: Mapped[dict[str, object]] = mapped_column(JSON, nullable=False, default=dict)
    final_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    gaps: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    recommendations: Mapped[list[object]] = mapped_column(JSON, nullable=False, default=list)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    input_tokens: Mapped[int] = mapped_column(nullable=False, default=0)
    output_tokens: Mapped[int] = mapped_column(nullable=False, default=0)
    total_tokens: Mapped[int] = mapped_column(nullable=False, default=0)
    estimated_cost: Mapped[Decimal | None] = mapped_column(Numeric(14, 6), nullable=True)
    cost_currency: Mapped[str | None] = mapped_column(String(3), nullable=True)
