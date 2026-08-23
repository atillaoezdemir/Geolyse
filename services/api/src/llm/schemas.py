from __future__ import annotations

from datetime import datetime
from typing import Any, Self

from pydantic import BaseModel

from packages.core.db.models.LLMStepRun import LLMStepRunMode, LLMStepRunStatus


class CustomerInputsRequestDto(BaseModel):
    inputs: dict[str, Any]


class CustomerInputsResponseDto(BaseModel):
    project_id: str
    inputs: dict[str, Any]


class DerivedVariablesResponseDto(BaseModel):
    project_id: str
    variables: dict[str, Any]


class LLMStepExecutionRequestDto(BaseModel):
    urls: list[str] | None = None


class LLMPagePreviewDto(BaseModel):
    url: str
    h1: str | None
    content_preview: str | None


class LLMPagePreviewExcludedDto(BaseModel):
    url: str
    reason: str


class LLMContextPageDto(BaseModel):
    url: str
    title: str | None = None


class LLMPagePreviewListResponseDto(BaseModel):
    project_id: str
    included_urls: list[LLMPagePreviewDto]
    excluded_urls: list[LLMPagePreviewExcludedDto]


class LLMStepExecutionResponseDto(BaseModel):
    run_id: str
    project_id: str
    criteria_code: str
    status: LLMStepRunStatus
    provider: str
    missing_input_keys: list[str]
    context_pages: list[LLMContextPageDto]
    result_score: float | None = None
    result_summary: str | None = None
    result_structured_output: dict[str, Any] | None = None
    result_payload: dict[str, Any] | None
    started_at: datetime
    finished_at: datetime | None


class LLMStepPageResultDto(BaseModel):
    run_id: str
    url: str | None
    title: str | None
    status: LLMStepRunStatus
    provider: str
    missing_input_keys: list[str]
    context_pages: list[LLMContextPageDto]
    result_score: float | None = None
    result_summary: str | None = None
    result_structured_output: dict[str, Any] | None = None
    result_payload: dict[str, Any] | None
    started_at: datetime
    finished_at: datetime | None

    @classmethod
    def from_row(cls, row: Any) -> Self:
        return cls(
            run_id=str(row.run_id),
            url=row.page_url,
            title=_parse_page_title(row.resolved_context),
            status=row.status,
            provider=row.provider,
            missing_input_keys=_parse_missing_input_keys(row.resolved_context),
            context_pages=_parse_context_pages(row.resolved_context),
            result_score=row.result_score,
            result_summary=row.result_summary,
            result_structured_output=row.result_structured_output,
            result_payload=row.result_payload,
            started_at=row.started_at,
            finished_at=row.finished_at,
        )


class LLMStepBatchExecutionResponseDto(BaseModel):
    batch_run_id: str
    project_id: str
    criteria_code: str
    mode: LLMStepRunMode
    provider: str
    total_pages: int
    completed_pages: int
    failed_pages: int
    not_configured_pages: int
    context_pages: list[LLMContextPageDto]
    page_results: list[LLMStepPageResultDto]
    started_at: datetime
    finished_at: datetime | None


class LLMStepHistoryItemDto(BaseModel):
    run_id: str
    criteria_code: str
    criteria_description: str
    mode: LLMStepRunMode
    status: LLMStepRunStatus
    provider: str
    error_message: str | None
    page_url: str | None = None
    context_pages: list[LLMContextPageDto]
    result_score: float | None
    result_summary: str | None
    result_structured_output: dict[str, Any] | None
    result_payload: dict[str, Any] | None
    page_results: list[LLMStepPageResultDto] = []
    started_at: datetime
    finished_at: datetime | None

    @classmethod
    def from_row(cls, row: Any) -> Self:
        return cls(
            run_id=str(row.run_id),
            criteria_code=row.criteria_code,
            criteria_description=row.criteria_description,
            mode=row.mode,
            status=row.status,
            provider=row.provider,
            error_message=row.error_message,
            page_url=row.page_url,
            context_pages=_parse_context_pages(row.resolved_context),
            result_score=row.result_score,
            result_summary=row.result_summary,
            result_structured_output=row.result_structured_output,
            result_payload=row.result_payload,
            started_at=row.started_at,
            finished_at=row.finished_at,
        )


def _parse_context_pages(resolved_context: Any) -> list[LLMContextPageDto]:
    if not isinstance(resolved_context, dict):
        return []

    page_previews = resolved_context.get("page_previews")
    if not isinstance(page_previews, list):
        return []

    parsed_pages: list[LLMContextPageDto] = []

    for item in page_previews:
        if not isinstance(item, dict):
            continue

        url = item.get("url")
        if not isinstance(url, str):
            continue

        h1 = item.get("h1")

        parsed_pages.append(
            LLMContextPageDto(
                url=url,
                title=h1 if isinstance(h1, str) else None,
            )
        )

    return parsed_pages


def _parse_missing_input_keys(resolved_context: Any) -> list[str]:
    if not isinstance(resolved_context, dict):
        return []

    missing_input_keys = resolved_context.get("missing_input_keys")
    if not isinstance(missing_input_keys, list):
        return []

    return [
        item
        for item in missing_input_keys
        if isinstance(item, str)
    ]


def _parse_page_title(resolved_context: Any) -> str | None:
    context_pages = _parse_context_pages(resolved_context)
    if not context_pages:
        return None

    return context_pages[0].title
