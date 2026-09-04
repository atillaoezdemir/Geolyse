from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field
from packages.core.db.models.FormalReport import FormalReport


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


class HistoricalScoreBandDto(BaseModel):
    label: str
    count: int


class HistoricalScorePointDto(BaseModel):
    analysis_at: datetime
    evaluation_run_id: str
    pipeline_run_id: str | None
    overall_score: float | None
    categories: list[HistoricalCategoryScoreDto]
    page_count: int = 0
    score_bands: list[HistoricalScoreBandDto] = Field(default_factory=list)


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
    last_analyzed: datetime | None = None
    score: float | None
    stars: float | None
    content_type: str | None
    summary: str | None
    gaps: list[str]
    score_status: ScoreStatus
    pdf_overview: ReportPdfOverviewDto | None = None
    page_content_evaluation: ReportPageContentEvaluationDto | None = None
    open_recommendation_count: int = 0
    highest_recommendation_priority: str | None = None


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
    project_total_pages: int
    page_score_sum: float
    page_score_average: float | None
    page_score_count: int
    limit: int
    offset: int
    sort_by: str = "title"
    sort_direction: str = "asc"
    pages: list[ReportPageRowDto]
    project_content_evaluation: ReportProjectContentEvaluationDto | None = None


class DashboardScoreBandDto(BaseModel):
    label: str
    count: int


class DashboardPageMoverDto(BaseModel):
    page_id: str
    title: str | None
    url: str
    previous_score: float | None
    current_score: float | None
    delta: float | None


class ProjectDashboardAnalyticsDto(BaseModel):
    project_id: str
    current_evaluation_run_id: str | None
    previous_evaluation_run_id: str | None
    current_score: float | None
    previous_score: float | None
    score_delta: float | None
    current_page_count: int
    previous_page_count: int
    current_pdf_average: float | None
    previous_pdf_average: float | None
    current_pdf_count: int
    previous_pdf_count: int
    current_open_recommendations: int
    previous_open_recommendations: int | None
    score_bands: list[DashboardScoreBandDto]
    page_movers: list[DashboardPageMoverDto]
    estimated_cost: float | None = None
    cost_currency: str | None = "USD"


class WorkspaceProjectRunPointDto(BaseModel):
    analysis_at: datetime
    score: float | None


class WorkspaceProjectSummaryDto(BaseModel):
    project: ReportProjectDto
    score: float | None
    previous_score: float | None
    score_delta: float | None
    scored_pages: int
    total_pages: int
    score_coverage: float | None
    urls_done: int
    urls_total: int
    urls_failed: int
    pdfs_parsed: int
    pdfs_total: int
    pdfs_failed: int
    pdf_score_average: float | None
    open_actions: int
    high_priority_actions: int
    latest_run_status: str | None
    latest_run_stage: str | None
    latest_run_at: datetime | None
    history: list[WorkspaceProjectRunPointDto]
    estimated_cost: float | None = None


class WorkspaceOverviewDto(BaseModel):
    project_count: int
    portfolio_score: float | None
    scored_pages: int
    total_pages: int
    score_coverage: float | None
    active_analyses: int
    crawl_pdf_failures: int
    open_actions: int
    high_priority_actions: int
    projects: list[WorkspaceProjectSummaryDto]
    total_spend: float | None = None
    cost_currency: str = "USD"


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


class ReportScoreProvenanceDto(BaseModel):
    source: str
    overall_score: float | None
    criteria_score_average: float | None
    scored_criteria_count: int
    total_criteria_count: int
    explanation: str


class ReportActionDto(BaseModel):
    id: str
    source: str
    title: str
    problem: str
    recommendation: str | None
    priority: str
    evidence_excerpt: str | None
    criterion_code: str | None = None
    step_code: str | None = None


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
    score_provenance: ReportScoreProvenanceDto
    source_pipeline_run_id: str | None = None
    actions: list[ReportActionDto] = Field(default_factory=list)


class ReportPdfSourcePageDto(BaseModel):
    page_id: str
    url: str
    title: str | None
    anchor_text: str | None


class ReportPdfRowDto(BaseModel):
    pdf_document_id: str
    url: str
    title: str | None
    file_name: str | None
    document_status: str
    score_status: ScoreStatus
    score: float | None
    page_count: int | None
    source_page_count: int
    fetched_at: datetime | None
    extraction_complete: bool
    has_ocr: bool
    error_message: str | None


class ReportPdfListDto(BaseModel):
    project: ReportProjectDto
    total: int
    limit: int
    offset: int
    status_counts: ReportStatusCountsDto
    score_average: float | None
    documents: list[ReportPdfRowDto]


class ReportPdfDetailDto(ReportPdfRowDto):
    final_url: str | None
    content_type: str | None
    content_length: int | None
    confidence: float | None
    pages_needing_ocr: list[int]
    pages_ocr_processed: list[int]
    pages_with_tables: list[int]
    pages_with_columns: list[int]
    is_complex_layout: bool
    has_encoding_issues: bool
    evaluation: ReportPdfEvaluationDto | None
    source_pages: list[ReportPdfSourcePageDto]


class FormalReportCreateDto(BaseModel):
    source_pipeline_run_id: UUID
    language: Literal["en", "de"]


class FormalReportDto(BaseModel):
    id: str
    project_id: str
    source_pipeline_run_id: str
    generation_pipeline_run_id: str
    language: str
    status: str
    document_number: str
    archive_version: int
    created_at: datetime
    file_name: str | None
    generated_at: datetime | None
    error_message: str | None
    provider: str | None
    model: str | None
    input_tokens: int
    output_tokens: int
    thinking_tokens: int
    total_tokens: int
    estimated_cost: Decimal | None
    cost_currency: str | None
    download_url: str | None = None
    preview_url: str | None = None

    @classmethod
    def from_model(
        cls,
        report: FormalReport,
        download_url: str | None = None,
        preview_url: str | None = None,
    ) -> "FormalReportDto":
        return cls(
            id=str(report.id), project_id=str(report.project_id),
            source_pipeline_run_id=str(report.source_pipeline_run_id),
            generation_pipeline_run_id=str(report.generation_pipeline_run_id),
            language=report.language.value, status=report.status.value,
            document_number=report.document_number, archive_version=report.archive_version,
            created_at=report.created_at, file_name=report.file_name,
            generated_at=report.generated_at, error_message=report.error_message,
            provider=report.provider, model=report.model, input_tokens=report.input_tokens,
            output_tokens=report.output_tokens, thinking_tokens=report.thinking_tokens,
            total_tokens=report.total_tokens, estimated_cost=report.estimated_cost,
            cost_currency=report.cost_currency, download_url=download_url, preview_url=preview_url,
        )


class FormalReportDetailDto(FormalReportDto):
    source_snapshot: dict[str, object] = Field(default_factory=dict)
    narrative: dict[str, object] = Field(default_factory=dict)
