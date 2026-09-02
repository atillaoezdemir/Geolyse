from __future__ import annotations

import enum
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, root_validator

from packages.core.db.models.RecommendationTask import (
    RecommendationPriority,
    RecommendationStatus,
)
from packages.core.pipeline_runs import PipelineRunStatus


class PageAnalysisStatus(str, enum.Enum):
    NOT_ANALYZED = "not_analyzed"
    QUEUED = "queued"
    ANALYZING = "analyzing"
    COMPLETED = "completed"
    FAILED = "failed"


class PageWorkflowStatus(str, enum.Enum):
    NOT_ANALYZED = "not_analyzed"
    ANALYZING = "analyzing"
    NEEDS_ATTENTION = "needs_attention"
    COMPLETED = "completed"
    DISMISSED = "dismissed"
    FAILED = "failed"


class PageTaskFilter(str, enum.Enum):
    ALL = "all"
    NEEDS_ATTENTION = "needs_attention"
    NOT_ANALYZED = "not_analyzed"
    ANALYZING = "analyzing"
    COMPLETED = "completed"
    DISMISSED = "dismissed"
    FAILED = "failed"


class PageTaskSort(str, enum.Enum):
    PRIORITY = "priority"
    RECOMMENDATIONS = "recommendations"
    NEWEST_ANALYSIS = "newest_analysis"
    OLDEST_UNRESOLVED = "oldest_unresolved"
    TITLE = "title"


class RecommendationTaskDto(BaseModel):
    id: UUID
    page_id: UUID
    evaluation_run_id: UUID | None
    description: str
    reason: str | None
    category: str | None
    priority: RecommendationPriority
    status: RecommendationStatus
    completed_at: datetime | None
    dismissed_at: datetime | None
    dismissal_reason: str | None
    created_at: datetime
    updated_at: datetime


class PageTaskDto(BaseModel):
    page_id: UUID
    title: str | None
    url: str
    crawl_status: str
    analysis_status: PageAnalysisStatus
    workflow_status: PageWorkflowStatus
    content_type: str | None
    recommendation_count: int
    open_recommendation_count: int
    done_recommendation_count: int
    dismissed_recommendation_count: int
    highest_priority: RecommendationPriority | None
    last_analyzed_at: datetime | None
    last_crawled_at: datetime | None
    analysis_error: str | None
    recommendations: list[RecommendationTaskDto]


class TaskSummaryDto(BaseModel):
    total_pages: int
    pages_requiring_action: int
    open_recommendations: int
    high_priority_recommendations: int
    completed_recommendations: int
    dismissed_recommendations: int


class ProjectTaskListDto(BaseModel):
    project_id: UUID
    summary: TaskSummaryDto
    total: int
    limit: int
    offset: int
    pages: list[PageTaskDto]


class RecommendationTaskUpdateDto(BaseModel):
    status: RecommendationStatus | None = None
    priority: RecommendationPriority | None = None
    dismissal_reason: str | None = Field(default=None, max_length=500)

    @root_validator
    def require_change(cls, values: dict[str, object]) -> dict[str, object]:
        if values.get("status") is None and values.get("priority") is None:
            raise ValueError("status or priority must be provided")
        return values


class PageAnalysisTriggerDto(BaseModel):
    pipeline_run_id: UUID
    status: PipelineRunStatus
    disposition: str = "created"
