from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any, Self
from uuid import UUID

from pydantic import BaseModel, Field

from packages.core.db.models.PipelineRun import PipelineRun
from packages.core.db.models.PipelineRunStage import PipelineRunStage
from packages.core.pipeline_runs import PipelineRunStageStatus, PipelineRunStatus


class PipelineRunCreateRequestDto(BaseModel):
    project_id: UUID | None = None
    sitemap_url: str | None = None
    seed_url: str | None = None
    domain: str | None = None
    discovery_limit: int | None = Field(default=None, ge=1)
    worker_limit: int | None = Field(default=None, ge=1)
    ai_limit: int | None = Field(default=None, ge=1, le=100)
    run_ai: bool = True
    force_ai: bool = False
    process_pdfs: bool = True
    pdf_batch_size: int | None = Field(default=None, ge=1, le=50)
    llm_only: bool = False
    url_ids: list[UUID] | None = None


class PipelineRunStageResponseDto(BaseModel):
    id: str
    name: str
    status: PipelineRunStageStatus
    attempt: int
    prefect_flow_run_id: str | None
    started_at: datetime | None
    completed_at: datetime | None
    metrics: dict[str, Any]
    error_count: int
    failure_reason: str | None

    @classmethod
    def from_model(cls, stage: PipelineRunStage) -> Self:
        return cls(
            id=str(stage.id),
            name=stage.stage_name,
            status=stage.status,
            attempt=stage.attempt,
            prefect_flow_run_id=stage.prefect_flow_run_id,
            started_at=stage.started_at,
            completed_at=stage.completed_at,
            metrics=stage.metrics or {},
            error_count=stage.error_count,
            failure_reason=stage.failure_reason,
        )


class PipelineRunTriggerResponseDto(BaseModel):
    id: str
    pipeline: str
    status: PipelineRunStatus
    prefect_flow_run_id: str | None

    @classmethod
    def from_model(cls, pipeline_run: PipelineRun) -> Self:
        return cls(
            id=str(pipeline_run.id),
            pipeline=pipeline_run.pipeline_name,
            status=pipeline_run.status,
            prefect_flow_run_id=pipeline_run.prefect_flow_run_id,
        )


class PipelineRunResponseDto(BaseModel):
    id: str
    pipeline: str
    status: PipelineRunStatus
    prefect_flow_run_id: str | None
    project_id: str | None
    created_at: datetime
    started_at: datetime | None
    completed_at: datetime | None
    error_type: str | None
    error_message: str | None
    current_stage: str | None = None
    config: dict[str, Any] = Field(default_factory=dict)
    result_summary: dict[str, Any] = Field(default_factory=dict)
    urls_discovered: int = 0
    urls_processed: int = 0
    pdfs_discovered: int = 0
    pdfs_parsed: int = 0
    pdfs_reused: int = 0
    pages_sent_to_llm: int = 0
    pages_reused: int = 0
    error_count: int = 0
    provider: str | None = None
    model: str | None = None
    input_tokens: int = 0
    output_tokens: int = 0
    thinking_tokens: int = 0
    total_tokens: int = 0
    estimated_cost: Decimal | None = None
    cost_currency: str | None = None
    stages: list[PipelineRunStageResponseDto] = Field(default_factory=list)

    @classmethod
    def from_model(
        cls,
        pipeline_run: PipelineRun,
        stages: list[PipelineRunStage] | None = None,
    ) -> Self:
        stage_rows = stages or []
        pdf_stage_metrics = next(
            (stage.metrics or {} for stage in stage_rows if stage.stage_name == "pdf_processing"),
            {},
        )
        reusable_page_stages = {"llm_evaluation", "page_content_aggregation"}
        pages_reused = sum(
            int((stage.metrics or {}).get("reused_count") or 0)
            for stage in stage_rows
            if stage.stage_name in reusable_page_stages
        )
        return cls(
            id=str(pipeline_run.id),
            pipeline=pipeline_run.pipeline_name,
            status=pipeline_run.status,
            prefect_flow_run_id=pipeline_run.prefect_flow_run_id,
            project_id=str(pipeline_run.project_id)
            if pipeline_run.project_id is not None
            else None,
            created_at=pipeline_run.created_at,
            started_at=pipeline_run.started_at,
            completed_at=pipeline_run.completed_at,
            error_type=pipeline_run.error_type,
            error_message=pipeline_run.error_message,
            current_stage=pipeline_run.current_stage,
            config=pipeline_run.config_snapshot or {},
            result_summary=pipeline_run.result_summary or {},
            urls_discovered=pipeline_run.urls_discovered,
            urls_processed=pipeline_run.urls_processed,
            pdfs_discovered=pipeline_run.pdfs_discovered,
            pdfs_parsed=pipeline_run.pdfs_parsed,
            pdfs_reused=int(pdf_stage_metrics.get("reused_snapshot_pdf_count") or 0),
            pages_sent_to_llm=pipeline_run.pages_sent_to_llm,
            pages_reused=pages_reused,
            error_count=pipeline_run.error_count,
            provider=pipeline_run.provider,
            model=pipeline_run.model,
            input_tokens=pipeline_run.input_tokens,
            output_tokens=pipeline_run.output_tokens,
            thinking_tokens=pipeline_run.thinking_tokens,
            total_tokens=pipeline_run.total_tokens,
            estimated_cost=pipeline_run.estimated_cost,
            cost_currency=pipeline_run.cost_currency,
            stages=[PipelineRunStageResponseDto.from_model(stage) for stage in stage_rows],
        )
