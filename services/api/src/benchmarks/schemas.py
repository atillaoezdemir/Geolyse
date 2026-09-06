from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class BenchmarkProjectConfigDto(BaseModel):
    project_id: Optional[UUID] = None
    name: Optional[str] = None
    domain: Optional[str] = None
    website_url: Optional[str] = None
    sitemap_url: Optional[str] = None
    faculty_name: Optional[str] = None
    include_path_prefixes: Optional[List[str]] = None
    exclude_path_prefixes: Optional[List[str]] = None
    allowed_hosts: Optional[List[str]] = None
    max_urls: Optional[int] = None
    max_depth: Optional[int] = None
    max_pdfs: Optional[int] = None
    role: str = Field(default="competitor")  # "primary" or "competitor"
    sort_order: int = Field(default=0)


class BenchmarkClusterCreateDto(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: Optional[str] = None
    preset_key: Optional[str] = None
    saved_preset_id: Optional[UUID] = None
    discipline: str = Field(default="informatik", min_length=1, max_length=50)
    projects: List[BenchmarkProjectConfigDto] = Field(default_factory=list)


class BenchmarkClusterUpdateDto(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    description: Optional[str] = None
    discipline: Optional[str] = Field(default=None, min_length=1, max_length=50)


class BenchmarkPresetUniversityDto(BaseModel):
    name: str
    domain: str
    website_url: str
    sitemap_url: Optional[str] = None
    role: str = "competitor"
    faculty_name: Optional[str] = None
    include_path_prefixes: List[str] = Field(default_factory=lambda: ["/"])
    exclude_path_prefixes: List[str] = Field(default_factory=list)
    allowed_hosts: List[str] = Field(default_factory=list)
    max_urls: int = Field(default=25)
    max_depth: int = Field(default=3)
    max_pdfs: int = Field(default=5)


class BenchmarkPresetTemplateDto(BaseModel):
    preset_key: str
    title: str
    description: str
    category: str
    discipline: str = "informatik"
    source: str = "system"
    id: Optional[UUID] = None
    suggested_projects: List[BenchmarkPresetUniversityDto]


class BenchmarkPresetSaveDto(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: Optional[str] = None
    discipline: str = Field(min_length=1, max_length=50)
    category: str = Field(default="Workspace", max_length=100)
    projects: List[BenchmarkProjectConfigDto] = Field(min_items=2)


class BenchmarkMemberConfigUpdateDto(BaseModel):
    website_url: Optional[str] = None
    include_path_prefixes: Optional[List[str]] = None
    exclude_path_prefixes: Optional[List[str]] = None
    allowed_hosts: Optional[List[str]] = None
    max_urls: Optional[int] = None
    max_depth: Optional[int] = None
    max_pdfs: Optional[int] = None


class BenchmarkMemberAddDto(BaseModel):
    project_id: UUID


class BenchmarkClusterMemberDto(BaseModel):
    project_id: UUID
    name: str
    domain: str
    website_url: str
    role: str
    sort_order: int
    include_path_prefixes: List[str] = Field(default_factory=list)
    allowed_hosts: List[str] = Field(default_factory=list)
    max_urls: int = 25
    max_depth: int = 3
    max_pdfs: int = 5
    exclude_path_prefixes: List[str] = Field(default_factory=list)
    sitemap_url: Optional[str] = None


class BenchmarkClusterDto(BaseModel):
    id: UUID
    name: str
    description: Optional[str] = None
    preset_key: Optional[str] = None
    discipline: str = "informatik"
    members: List[BenchmarkClusterMemberDto] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime


class BenchmarkClusterListDto(BaseModel):
    clusters: List[BenchmarkClusterDto]
    total_count: int


class BenchmarkPageMatchCreateDto(BaseModel):
    primary_page_id: UUID
    competitor_page_id: UUID
    match_type: str = Field(default="manual")
    notes: Optional[str] = None


class BenchmarkLeaderboardItemDto(BaseModel):
    project_id: str
    name: str
    domain: str
    website_url: str
    role: str
    sort_order: int
    overall_score: float
    star_rating: float
    total_pages: int
    status: str
    latest_pipeline_run_id: Optional[str] = None
    latest_stage: Optional[str] = None
    error_message: Optional[str] = None
    criteria: Dict[str, float] = Field(default_factory=dict)
    categories: Dict[str, Any] = Field(default_factory=dict)
    estimated_cost: Optional[float] = None


class BenchmarkRadarOverlayDto(BaseModel):
    criterion_code: str
    criterion_name: str
    scores: Dict[str, Optional[float]] = Field(default_factory=dict)


class BenchmarkCategoryComparisonDto(BaseModel):
    category_code: str
    category_name: str
    project_scores: Dict[str, Dict[str, Any]] = Field(default_factory=dict)


class BenchmarkPageDuelDto(BaseModel):
    match_id: str
    match_type: str
    primary_page: Dict[str, Any]
    competitor_page: Dict[str, Any]
    competitor_name: str
    winner: str
    notes: Optional[str] = None


class BenchmarkClusterAnalyticsDto(BaseModel):
    cluster_id: str
    name: str
    description: Optional[str] = None
    preset_key: Optional[str] = None
    leaderboard: List[BenchmarkLeaderboardItemDto] = Field(default_factory=list)
    radar_overlay: List[BenchmarkRadarOverlayDto] = Field(default_factory=list)
    category_benchmarks: List[BenchmarkCategoryComparisonDto] = Field(default_factory=list)
    page_duels: List[BenchmarkPageDuelDto] = Field(default_factory=list)


class CurriculumSignalDto(BaseModel):
    degree: str
    standard_semesters: int
    ects: int
    praxissemester_info: str
    has_mandatory_internship: bool
    internship_weeks: Optional[str] = None
    vorpraxis_info: str
    admission_status: str
    is_nc_free: bool
    application_window: str
    intakes: List[str] = Field(default_factory=list)
    study_model: str
    twin_or_international: str
    semester_fee: str
    campus_location: str
    accreditation: str
    career_profiles: List[str] = Field(default_factory=list)
    geo_positioning_summary: str = ""
    evidence_source_url: Optional[str] = None
    last_verified_date: str = "23.08.2026"


class CurriculumProgramComparisonDto(BaseModel):
    project_id: str
    name: str
    domain: str
    website_url: str
    role: str
    sort_order: int
    signal: CurriculumSignalDto


class CurriculumMatrixResponseDto(BaseModel):
    cluster_id: str
    discipline: str
    available_disciplines: List[str] = Field(default_factory=list)
    primary_institution: Optional[CurriculumProgramComparisonDto] = None
    competitors: List[CurriculumProgramComparisonDto] = Field(default_factory=list)
    all_members: List[CurriculumProgramComparisonDto] = Field(default_factory=list)


class CurriculumSignalUpdateDto(BaseModel):
    degree: Optional[str] = None
    standard_semesters: Optional[int] = None
    ects: Optional[int] = None
    praxissemester_info: Optional[str] = None
    has_mandatory_internship: Optional[bool] = None
    internship_weeks: Optional[str] = None
    vorpraxis_info: Optional[str] = None
    admission_status: Optional[str] = None
    is_nc_free: Optional[bool] = None
    application_window: Optional[str] = None
    study_model: Optional[str] = None
    twin_or_international: Optional[str] = None
    semester_fee: Optional[str] = None
    campus_location: Optional[str] = None
    accreditation: Optional[str] = None
    geo_positioning_summary: Optional[str] = None
