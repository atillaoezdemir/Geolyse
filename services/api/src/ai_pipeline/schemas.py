from __future__ import annotations

from pydantic import BaseModel


class AdminCriterionDto(BaseModel):
    id: str
    code: str
    name: str
    description: str
    weight: float | None
    is_active: bool


class AdminStepDto(BaseModel):
    id: str
    criterion_id: str | None
    code: str
    name: str
    description: str
    prompt_template: str
    input_keys: list[str]
    parser_code: str
    depends_on_step_code: str | None
    is_active: bool


class AdminContentTypeDto(BaseModel):
    id: str
    code: str
    name: str
    description: str
    is_active: bool
    enabled_criteria: list[str]


class AdminPipelineConfigDto(BaseModel):
    score_contract_version: str
    aggregation_method: str
    content_types: list[AdminContentTypeDto]
    criteria: list[AdminCriterionDto]
    steps: list[AdminStepDto]


class UpdateStepPromptRequest(BaseModel):
    prompt_template: str
    is_active: bool | None = None


class UpdateContentTypeCriteriaRequest(BaseModel):
    enabled_criteria: list[str]


class TriggerEvaluationRequest(BaseModel):
    limit: int = 20
    force: bool = False
    url_ids: list[str] | None = None


class TriggerEvaluationResponse(BaseModel):
    project_id: str
    count: int
    runs: list[dict[str, object]]
    pipeline_run_id: str | None = None
    status: str | None = None


class FetchSiteRequest(BaseModel):
    website_url: str
    name: str | None = None
    sitemap_url: str | None = None
    discovery_limit: int = 20
    worker_limit: int = 10
    run_ai: bool = False
    ai_limit: int = 5
    force_ai: bool = False


class FetchSiteResponse(BaseModel):
    project_id: str
    project_name: str
    domain: str
    website_url: str
    discovery_limit: int
    worker_limit: int
    ai_run_count: int
    ai_runs: list[dict[str, object]]
    pipeline_run_id: str | None = None
    status: str | None = None
