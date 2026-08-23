from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import DateTime, ForeignKey, Integer, JSON, Numeric, String, Text
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from packages.core.db.models.Base import BaseModel


class PdfLlmEvaluationRun(BaseModel):
    __tablename__ = "pdf_llm_evaluation_runs"

    project_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    pdf_document_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("pdf_documents.id", ondelete="CASCADE"), nullable=False, index=True
    )
    pdf_content_snapshot_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("pdf_content_snapshots.id", ondelete="CASCADE"), nullable=False, index=True
    )
    pipeline_run_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("pipeline_runs.id", ondelete="SET NULL"), nullable=True, index=True
    )
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="pending")
    provider: Mapped[str] = mapped_column(String(100), nullable=False)
    model: Mapped[str] = mapped_column(String(100), nullable=False)
    chunk_prompt_template: Mapped[str] = mapped_column(Text, nullable=False)
    aggregation_prompt_template: Mapped[str] = mapped_column(Text, nullable=False)
    aggregation_rendered_prompt: Mapped[str | None] = mapped_column(Text, nullable=True)
    aggregation_raw_response: Mapped[str | None] = mapped_column(Text, nullable=True)
    aggregation_status: Mapped[str] = mapped_column(String(32), nullable=False, default="pending")
    aggregation_retry_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    aggregation_error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    aggregation_input_tokens: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    aggregation_output_tokens: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    aggregation_total_tokens: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    aggregation_estimated_cost: Mapped[Decimal | None] = mapped_column(Numeric(14, 6), nullable=True)
    final_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    executive_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    gaps: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    recommendations: Mapped[list[object]] = mapped_column(JSON, nullable=False, default=list)
    result_payload: Mapped[dict[str, object]] = mapped_column(JSON, nullable=False, default=dict)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    input_tokens: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    output_tokens: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    total_tokens: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    estimated_cost: Mapped[Decimal | None] = mapped_column(Numeric(14, 6), nullable=True)
    cost_currency: Mapped[str | None] = mapped_column(String(3), nullable=True)
