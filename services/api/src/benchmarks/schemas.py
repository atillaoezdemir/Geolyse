from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field


class BenchmarkProjectConfigDto(BaseModel):
    project_id: UUID
    role: str = Field(default="competitor")  # "primary" or "competitor"
    sort_order: int = Field(default=0)


class BenchmarkClusterCreateDto(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: Optional[str] = None
    preset_key: Optional[str] = None
    projects: List[BenchmarkProjectConfigDto] = Field(default_factory=list)


class BenchmarkPresetUniversityDto(BaseModel):
    name: str
    domain: str
    website_url: str
    sitemap_url: Optional[str] = None
    role: str = "competitor"


class BenchmarkPresetTemplateDto(BaseModel):
    preset_key: str
    title: str
    description: str
    category: str
    suggested_projects: List[BenchmarkPresetUniversityDto]


class BenchmarkClusterMemberDto(BaseModel):
    project_id: UUID
    name: str
    domain: str
    website_url: str
    role: str
    sort_order: int


class BenchmarkClusterDto(BaseModel):
    id: UUID
    name: str
    description: Optional[str] = None
    preset_key: Optional[str] = None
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


class BenchmarkRadarOverlayDto(BaseModel):
    criterion_code: str
    criterion_name: str
    scores: Dict[str, float] = Field(default_factory=dict)


class BenchmarkCategoryComparisonDto(BaseModel):
    category_code: str
    category_name: str
    project_scores: Dict[str, Dict[str, Any]] = Field(default_factory=dict)


class BenchmarkPageDuelDto(BaseModel):
    match_id: str
    match_type: str
    primary_page: Dict[str, Any]
    competitor_page: Dict[str, Any]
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
