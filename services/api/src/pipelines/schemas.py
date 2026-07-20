from __future__ import annotations

from datetime import datetime
from typing import Self
from uuid import UUID

from pydantic import BaseModel, Field

from packages.core.db.models.PipelineRun import PipelineRun
from packages.core.pipeline_runs import PipelineRunStatus


class PipelineRunCreateRequestDto(BaseModel):
    project_id: UUID | None = None
    sitemap_url: str | None = None
    seed_url: str | None = None
    domain: str | None = None
    discovery_limit: int | None = Field(default=None, ge=1)
    worker_limit: int | None = Field(default=None, ge=1)
    classification_limit: int | None = Field(default=None, ge=1)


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

    @classmethod
    def from_model(cls, pipeline_run: PipelineRun) -> Self:
        return cls(
            id=str(pipeline_run.id),
            pipeline=pipeline_run.pipeline_name,
            status=pipeline_run.status,
            prefect_flow_run_id=pipeline_run.prefect_flow_run_id,
            project_id=str(pipeline_run.project_id) if pipeline_run.project_id is not None else None,
            created_at=pipeline_run.created_at,
            started_at=pipeline_run.started_at,
            completed_at=pipeline_run.completed_at,
            error_type=pipeline_run.error_type,
            error_message=pipeline_run.error_message,
        )
