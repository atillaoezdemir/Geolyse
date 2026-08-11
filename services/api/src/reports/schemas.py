from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel


ScoreStatus = Literal["completed", "partial", "pending", "failed", "not_available"]


class ReportProjectDto(BaseModel):
    id: str
    name: str
    domain: str
    website_url: str


class ReportStatusCountsDto(BaseModel):
    total: int
    pending: int
    processing: int
    done: int
    failed: int
    scored: int


class ReportPageRowDto(BaseModel):
    page_id: str
    url: str
    title: str | None
    h1: str | None
    status: str
    last_crawled: datetime | None
    score: float | None
    stars: float | None
    content_type: str | None
    summary: str | None
    gaps: list[str]
    score_status: ScoreStatus


class ReportPageListDto(BaseModel):
    score_contract_version: str
    aggregation_method: str
    project: ReportProjectDto
    status_counts: ReportStatusCountsDto
    project_score: float | None
    project_stars: float | None
    aggregate_score: float | None
    scored_pages: int
    total_pages: int
    limit: int
    offset: int
    pages: list[ReportPageRowDto]


class ReportCriterionDetailDto(BaseModel):
    criterion_code: str | None
    criterion_name: str | None
    score: float | None
    score_max: float | None
    normalized_score: float | None
    summary: str | None
    gaps: list[str]
    recommendations: list[str]


class ReportStepDetailDto(BaseModel):
    step_code: str
    criterion_code: str | None
    status: str
    parse_status: str | None
    score: float | None
    score_max: float | None
    prompt_template: str
    rendered_prompt: str
    raw_response: str | None
    parsed_output: dict[str, object] | None


class ReportPageDetailDto(ReportPageRowDto):
    first_500_words: str | None
    error: str | None
    provider: str | None
    model: str | None
    started_at: datetime | None
    finished_at: datetime | None
    recommended_actions: list[str]
    criteria: list[ReportCriterionDetailDto]
    steps: list[ReportStepDetailDto]
