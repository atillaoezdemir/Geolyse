from __future__ import annotations

from collections import defaultdict
from uuid import UUID

from packages.core.db.models.LLMStepRun import LLMStepRunMode, LLMStepRunStatus
from infra.db.session import get_session
from packages.core.db.models.Project import Project
from packages.core.db.repositories.LLMCriterionRepository import LLMCriterionRepository
from packages.core.db.repositories.LLMCustomerInputRepository import LLMCustomerInputRepository
from packages.core.db.repositories.LLMDerivedVariableRepository import LLMDerivedVariableRepository
from packages.core.db.repositories.LLMStepResultRepository import LLMStepResultRepository
from packages.core.db.repositories.LLMStepRunRepository import LLMStepRunRepository
from packages.core.db.repositories.ProjectRepository import ProjectRepository
from packages.core.db.repositories.URLRepository import _normalize_url_for_storage
from services.api.src.llm.context_resolver import LLMContextResolver
from services.api.src.llm.provider import GeminiAPIProvider, LLMProvider
from services.api.src.llm.schemas import (
    CustomerInputsResponseDto,
    DerivedVariablesResponseDto,
    LLMContextPageDto,
    LLMPagePreviewDto,
    LLMPagePreviewExcludedDto,
    LLMPagePreviewListResponseDto,
    LLMStepBatchExecutionResponseDto,
    LLMStepExecutionResponseDto,
    LLMStepExecutionRequestDto,
    LLMStepHistoryItemDto,
    LLMStepPageResultDto,
)


def save_customer_inputs(
    project_id: str,
    inputs: dict[str, object],
) -> CustomerInputsResponseDto | None:
    project_uuid = UUID(project_id)

    with get_session() as session:
        if _find_project(session=session, project_id=project_uuid) is None:
            return None

        LLMCustomerInputRepository.upsert_many(
            session=session,
            project_id=project_uuid,
            values=inputs,
        )
        stored_inputs = LLMCustomerInputRepository.find_map_by_project(
            session=session,
            project_id=project_uuid,
        )

    return CustomerInputsResponseDto(
        project_id=project_id,
        inputs=stored_inputs,
    )


def get_derived_variables(
    project_id: str,
) -> DerivedVariablesResponseDto | None:
    project_uuid = UUID(project_id)

    with get_session() as session:
        if _find_project(session=session, project_id=project_uuid) is None:
            return None

        variables = LLMDerivedVariableRepository.find_map_by_project(
            session=session,
            project_id=project_uuid,
        )

    return DerivedVariablesResponseDto(
        project_id=project_id,
        variables=variables,
    )


def get_page_previews(
    project_id: str,
) -> LLMPagePreviewListResponseDto | None:
    project_uuid = UUID(project_id)
    resolver = LLMContextResolver()

    with get_session() as session:
        if _find_project(session=session, project_id=project_uuid) is None:
            return None

        context = resolver.resolve(
            session=session,
            project_id=project_uuid,
            criterion=_build_preview_criterion(),
        )

    return LLMPagePreviewListResponseDto(
        project_id=project_id,
        included_urls=[LLMPagePreviewDto(**row) for row in context.page_previews],
        excluded_urls=[LLMPagePreviewExcludedDto(**row) for row in context.excluded_urls],
    )


def execute_step(
    project_id: str,
    criteria_code: str,
    mode: LLMStepRunMode = LLMStepRunMode.AGGREGATE,
    request: LLMStepExecutionRequestDto | None = None,
    provider: LLMProvider | None = None,
) -> LLMStepExecutionResponseDto | LLMStepBatchExecutionResponseDto | None:
    project_uuid = UUID(project_id)
    resolved_provider = provider or GeminiAPIProvider()
    resolver = LLMContextResolver()

    with get_session() as session:
        if _find_project(session=session, project_id=project_uuid) is None:
            return None

        criterion = LLMCriterionRepository.find_by_code(
            session=session,
            code=criteria_code,
        )
        if criterion is None or not criterion.is_active:
            return None

        context = resolver.resolve(
            session=session,
            project_id=project_uuid,
            criterion=criterion,
        )

        if mode == LLMStepRunMode.PER_PAGE:
            return _execute_per_page_step(
                session=session,
                project_id=project_id,
                project_uuid=project_uuid,
                criterion=criterion,
                context=context.to_payload(),
                request=request,
                provider=resolved_provider,
            )

        step_run = LLMStepRunRepository.create(
            session=session,
            project_id=project_uuid,
            criterion_id=criterion.id,
            resolved_context=context.to_payload(),
            provider=resolved_provider.provider_name,
            mode=LLMStepRunMode.AGGREGATE,
        )

        provider_result = resolved_provider.execute(
            criterion=criterion,
            context=context.to_payload(),
        )

        LLMStepRunRepository.update_status(
            session=session,
            step_run=step_run,
            status=provider_result.status,
            error_message=provider_result.error_message,
        )

        result_payload = provider_result.payload or None

        if result_payload is not None:
            LLMStepResultRepository.create_or_update(
                session=session,
                step_run_id=step_run.id,
                payload=provider_result.payload,
                score=provider_result.score,
                summary=provider_result.summary,
                structured_output=provider_result.structured_output,
            )

        if provider_result.derived_variables:
            LLMDerivedVariableRepository.upsert_many(
                session=session,
                project_id=project_uuid,
                values=provider_result.derived_variables,
                source_step_run_id=step_run.id,
            )

        return LLMStepExecutionResponseDto(
            run_id=str(step_run.id),
            project_id=project_id,
            criteria_code=criterion.code,
            status=step_run.status,
            provider=step_run.provider,
            missing_input_keys=context.missing_input_keys,
            context_pages=[
                LLMContextPageDto(
                    url=row["url"],
                    title=row.get("h1") if isinstance(row.get("h1"), str) else None,
                )
                for row in context.page_previews
            ],
            result_score=provider_result.score,
            result_summary=provider_result.summary,
            result_structured_output=provider_result.structured_output,
            result_payload=result_payload,
            started_at=step_run.started_at,
            finished_at=step_run.finished_at,
        )


def get_step_history(
    project_id: str,
) -> list[LLMStepHistoryItemDto] | None:
    project_uuid = UUID(project_id)

    with get_session() as session:
        if _find_project(session=session, project_id=project_uuid) is None:
            return None

        rows = LLMStepRunRepository.find_history_by_project(
            session=session,
            project_id=project_uuid,
        )

        child_rows = LLMStepRunRepository.find_children_by_parent_ids(
            session=session,
            parent_run_ids=[row.run_id for row in rows if row.mode == LLMStepRunMode.PER_PAGE],
        )

    children_by_parent_id: dict[UUID, list[LLMStepPageResultDto]] = defaultdict(list)
    for child_row in child_rows:
        children_by_parent_id[child_row.parent_step_run_id].append(
            LLMStepPageResultDto.from_row(child_row),
        )

    history_items: list[LLMStepHistoryItemDto] = []
    for row in rows:
        history_item = LLMStepHistoryItemDto.from_row(row)
        history_item.page_results = children_by_parent_id.get(row.run_id, [])
        history_items.append(history_item)

    return history_items


def _find_project(
    session,
    project_id: UUID,
) -> Project | None:
    return ProjectRepository.find_by_id(session=session, entity_id=project_id)


def _build_preview_criterion():
    from packages.core.db.models.LLMCriterion import LLMCriterion

    return LLMCriterion(
        code="preview",
        description="Preview criterion",
        required_input_keys=[],
        expected_output_schema={},
        is_active=True,
    )


def _execute_per_page_step(
    session,
    project_id: str,
    project_uuid: UUID,
    criterion,
    context: dict[str, object],
    request: LLMStepExecutionRequestDto | None,
    provider: LLMProvider,
) -> LLMStepBatchExecutionResponseDto:
    selected_pages = _select_context_pages(
        context=context,
        request=request,
    )
    if not selected_pages:
        raise ValueError("No eligible page previews found for per_page mode")

    parent_run = LLMStepRunRepository.create(
        session=session,
        project_id=project_uuid,
        criterion_id=criterion.id,
        resolved_context={
            **context,
            "page_previews": selected_pages,
        },
        provider=provider.provider_name,
        mode=LLMStepRunMode.PER_PAGE,
    )

    page_results: list[LLMStepPageResultDto] = []
    child_statuses: list[LLMStepRunStatus] = []

    for page in selected_pages:
        page_url = str(page["url"])
        page_title = _page_title(page)
        missing_input_keys = _missing_input_keys(context)

        child_context = {
            **context,
            "page_previews": [page],
        }
        child_run = LLMStepRunRepository.create(
            session=session,
            project_id=project_uuid,
            criterion_id=criterion.id,
            resolved_context=child_context,
            provider=provider.provider_name,
            mode=LLMStepRunMode.PER_PAGE,
            parent_step_run_id=parent_run.id,
            page_url=page_url,
        )

        provider_result = provider.execute(
            criterion=criterion,
            context=child_context,
        )

        LLMStepRunRepository.update_status(
            session=session,
            step_run=child_run,
            status=provider_result.status,
            error_message=provider_result.error_message,
        )

        if provider_result.payload:
            LLMStepResultRepository.create_or_update(
                session=session,
                step_run_id=child_run.id,
                payload=provider_result.payload,
                score=provider_result.score,
                summary=provider_result.summary,
                structured_output=provider_result.structured_output,
            )

        if provider_result.derived_variables:
            LLMDerivedVariableRepository.upsert_many(
                session=session,
                project_id=project_uuid,
                values=provider_result.derived_variables,
                source_step_run_id=child_run.id,
            )

        child_statuses.append(child_run.status)
        page_results.append(
            LLMStepPageResultDto(
                run_id=str(child_run.id),
                url=child_run.page_url,
                title=page_title,
                status=child_run.status,
                provider=child_run.provider,
                missing_input_keys=missing_input_keys,
                context_pages=[
                    LLMContextPageDto(
                        url=page_url,
                        title=page_title,
                    )
                ],
                result_score=provider_result.score,
                result_summary=provider_result.summary,
                result_structured_output=provider_result.structured_output,
                result_payload=provider_result.payload or None,
                started_at=child_run.started_at,
                finished_at=child_run.finished_at,
            )
        )

    parent_status = _resolve_parent_status(child_statuses)
    LLMStepRunRepository.update_status(
        session=session,
        step_run=parent_run,
        status=parent_status,
        error_message=_build_parent_error_message(page_results),
    )

    completed_pages = sum(1 for item in page_results if item.status == LLMStepRunStatus.COMPLETED)
    failed_pages = sum(1 for item in page_results if item.status == LLMStepRunStatus.FAILED)
    not_configured_pages = sum(
        1 for item in page_results if item.status == LLMStepRunStatus.NOT_CONFIGURED
    )

    return LLMStepBatchExecutionResponseDto(
        batch_run_id=str(parent_run.id),
        project_id=project_id,
        criteria_code=criterion.code,
        mode=LLMStepRunMode.PER_PAGE,
        provider=parent_run.provider,
        total_pages=len(page_results),
        completed_pages=completed_pages,
        failed_pages=failed_pages,
        not_configured_pages=not_configured_pages,
        context_pages=[
            LLMContextPageDto(
                url=str(page["url"]),
                title=_page_title(page),
            )
            for page in selected_pages
        ],
        page_results=page_results,
        started_at=parent_run.started_at,
        finished_at=parent_run.finished_at,
    )


def _select_context_pages(
    context: dict[str, object],
    request: LLMStepExecutionRequestDto | None,
) -> list[dict[str, object]]:
    page_previews = context.get("page_previews")
    if not isinstance(page_previews, list):
        return []

    eligible_pages = [
        page
        for page in page_previews
        if isinstance(page, dict) and isinstance(page.get("url"), str)
    ]
    if request is None or not request.urls:
        return eligible_pages

    eligible_by_url = {
        _normalize_url_for_storage(str(page["url"])): page
        for page in eligible_pages
    }
    selected_pages: list[dict[str, object]] = []
    invalid_urls: list[str] = []

    for raw_url in request.urls:
        normalized_url = _normalize_url_for_storage(raw_url)
        page = eligible_by_url.get(normalized_url)
        if page is None:
            invalid_urls.append(raw_url)
            continue
        selected_pages.append(page)

    if invalid_urls:
        raise ValueError(f"Invalid or ineligible URLs for per_page mode: {invalid_urls}")

    return selected_pages


def _resolve_parent_status(
    child_statuses: list[LLMStepRunStatus],
) -> LLMStepRunStatus:
    if any(status == LLMStepRunStatus.FAILED for status in child_statuses):
        return LLMStepRunStatus.FAILED

    if child_statuses and all(status == LLMStepRunStatus.NOT_CONFIGURED for status in child_statuses):
        return LLMStepRunStatus.NOT_CONFIGURED

    return LLMStepRunStatus.COMPLETED


def _build_parent_error_message(
    page_results: list[LLMStepPageResultDto],
) -> str | None:
    failed_urls = [
        page_result.url
        for page_result in page_results
        if page_result.status == LLMStepRunStatus.FAILED and page_result.url is not None
    ]
    if not failed_urls:
        return None

    return f"Per-page execution failed for URLs: {failed_urls}"


def _missing_input_keys(context: dict[str, object]) -> list[str]:
    raw_missing_input_keys = context.get("missing_input_keys")
    if not isinstance(raw_missing_input_keys, list):
        return []

    return [
        item
        for item in raw_missing_input_keys
        if isinstance(item, str)
    ]


def _page_title(page: dict[str, object]) -> str | None:
    raw_h1 = page.get("h1")
    if isinstance(raw_h1, str):
        return raw_h1

    return None
