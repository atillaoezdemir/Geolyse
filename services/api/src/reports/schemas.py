from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, Field


ScoreStatus = Literal["completed", "partial", "pending", "failed", "not_available"]


class ReportUnavailableInputDto(BaseModel):
    status: str
    reason: str
    pdf_document_id: str | None = None
    evaluation_run_id: str | None = None
    url_id: str | None = None
    url: str | None = None


class ReportHtmlEvaluationDto(BaseModel):
    evaluation_run_id: str
    status: str
    score: float | None
    score_max: float | None
    summary: str | None
    gaps: list[str]
    recommendations: list[str]


class ReportPdfEvaluationDto(BaseModel):
    evaluation_run_id: str | None
    pdf_document_id: str
    title: str | None
    url: str
    status: str
    score: float | None
    summary: str | None
    strengths: list[str]
    gaps: list[str]
    recommendations: list[object]
    extraction_quality_issues: list[str]
    input_tokens: int
    output_tokens: int
    total_tokens: int
    estimated_cost: Decimal | None
    cost_currency: str | None
    error_message: str | None = None


class ReportPdfOverviewDto(BaseModel):
    status: str
    pdf_count: int
    completed_count: int
    overall_score: float | None
    summary: str | None
    strengths: list[str]
    gaps: list[str]
    recommendations: list[object]


class ReportPageContentEvaluationDto(BaseModel):
    evaluation_run_id: str
    status: str
    score: float | None
    summary: str | None
    html_strengths: list[str]
    html_gaps: list[str]
    pdf_contributions: list[str]
    cross_content_issues: list[str]
    recommendations: list[object]
    provider: str
    model: str
    input_tokens: int
    output_tokens: int
    total_tokens: int
    estimated_cost: Decimal | None
    cost_currency: str | None
    linked_pdf_count: int = 0
    included_pdf_count: int = 0
    unavailable_pdf_count: int = 0
    unavailable_pdfs: list[ReportUnavailableInputDto] = Field(default_factory=list)


class ReportProjectContentEvaluationDto(BaseModel):
    evaluation_run_id: str
    status: str
    score: float | None
    summary: str | None
    strongest_topics: list[str]
    recurring_gaps: list[str]
    prioritized_recommendations: list[object]
    page_count: int
    provider: str
    model: str
    input_tokens: int
    output_tokens: int
    total_tokens: int
    estimated_cost: Decimal | None
    cost_currency: str | None
    requested_page_count: int = 0
    included_page_count: int = 0
    unavailable_page_count: int = 0
    unavailable_pages: list[ReportUnavailableInputDto] = Field(default_factory=list)
    summary_status: str | None = None


class HistoricalCategoryScoreDto(BaseModel):
    code: str
    name: str
    score: float


class HistoricalScorePointDto(BaseModel):
    analysis_at: datetime
    evaluation_run_id: str
    pipeline_run_id: str | None
    overall_score: float | None
    categories: list[HistoricalCategoryScoreDto]


class ProjectScoreHistoryDto(BaseModel):
    project_id: str
    score_min: int = 0
    score_max: int = 100
    points: list[HistoricalScorePointDto]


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
    pdf_overview: ReportPdfOverviewDto | None = None
    page_content_evaluation: ReportPageContentEvaluationDto | None = None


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
    project_content_evaluation: ReportProjectContentEvaluationDto | None = None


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


class ReportPageSignalDto(BaseModel):
    signal_key: str
    instance_key: str
    status: str
    detector: str
    evidence_excerpt: str | None
    details: dict[str, object]


class ReportPageAuditDto(BaseModel):
    audit_run_id: str
    status: str
    audit_version: str
    declared_language: str | None
    detected_language: str | None
    language_confidence: float | None
    completed_at: datetime | None
    valid_count: int
    missing_count: int
    not_applicable_count: int
    signals: list[ReportPageSignalDto]


class ReportPageDetailDto(ReportPageRowDto):
    content_preview: str | None
    error: str | None
    provider: str | None
    model: str | None
    started_at: datetime | None
    finished_at: datetime | None
    recommended_actions: list[str]
    criteria: list[ReportCriterionDetailDto]
    steps: list[ReportStepDetailDto]
    html_evaluation: ReportHtmlEvaluationDto | None = None
    linked_pdf_evaluations: list[ReportPdfEvaluationDto] = Field(default_factory=list)
    page_audit: ReportPageAuditDto | None = None
