from __future__ import annotations

import asyncio
import inspect
import os
from collections.abc import Callable
from contextlib import suppress
from decimal import Decimal
from typing import Any, Awaitable, cast
from uuid import UUID

from prefect import flow, get_run_logger
from sqlalchemy import select
from sqlalchemy.orm import Session

from flows.llm_scoring.content_aggregation import resolve_analysis_scope
from flows.llm_scoring.content_aggregation_flow import (
    page_content_aggregation_flow,
    project_content_aggregation_flow,
)
from flows.llm_scoring.llm_scoring import page_level_geo_evaluation_flow
from flows.page_audit.page_audit_flow import page_audit_flow
from flows.llm_scoring.pdf_llm import project_pdf_geo_evaluation_flow
from flows.sitemap_flow import pdf_processing_flow, sitemap_flow
from flows.worker_flow import worker_flow
from infra.db.session import get_session
from packages.core.db.models.PipelineRun import PipelineRun
from packages.core.db.models.Project import Project
from packages.core.db.models.PageContentEvaluationRun import PageContentEvaluationRun
from packages.core.db.models.URL import URL
from packages.core.db.repositories.PipelineRunRepository import PipelineRunRepository
from packages.core.db.repositories.ProjectRepository import ProjectRepository
from packages.core.pipeline_orchestration.completion_notifications import (
    deliver_pipeline_completion_notification,
)
from packages.core.pipeline_runs import (
    PipelineStageName,
    PipelineRunStatus,
    sanitized_pipeline_exception_message,
    sanitized_pipeline_exception_type,
)


DEFAULT_WORKER_LIMIT = 20
DEFAULT_AI_LIMIT = 20


@flow(name="project-analysis-flow")
async def geolyse_pipeline_flow(
    pipeline_run_id: UUID | str | None = None,
    project_id: UUID | None = None,
    sitemap_url: str | None = None,
    seed_url: str | None = None,
    domain: str | None = None,
    discovery_limit: int | None = None,
    worker_limit: int = DEFAULT_WORKER_LIMIT,
    ai_limit: int = DEFAULT_AI_LIMIT,
    run_ai: bool = True,
    force_ai: bool = False,
    process_pdfs: bool = True,
    max_pdf_documents: int | None = None,
    pdf_batch_size: int = 5,
    html_llm_page_batch_size: int | None = None,
    page_aggregation_batch_size: int | None = None,
    llm_only: bool = False,
    url_ids: list[UUID | str] | None = None,
    targeted_url_ids: list[UUID | str] | None = None,
    crawl_config_override: dict[str, Any] | None = None,
) -> None:
    logger = get_run_logger()
    pipeline_run_tracker = PipelineRunTracker(
        pipeline_run_id=pipeline_run_id,
        pipeline_name="project-analysis",
        prefect_flow_run_id=_current_prefect_flow_run_id(),
    )

    heartbeat_task: asyncio.Task[None] | None = None
    try:
        pipeline_run_tracker.mark_running()
        pipeline_run_tracker.heartbeat()
        heartbeat_task = asyncio.create_task(pipeline_run_tracker.heartbeat_loop())

        if project_id is None:
            raise ValueError("project_id is required for project-analysis")

        resolved_project_id = project_id
        project = _load_project(resolved_project_id)
        resolved_sitemap_url = sitemap_url if sitemap_url is not None else project.sitemap_url
        resolved_seed_url = seed_url or project.website_url or project.base_url
        logger.info(
            "geolyse_pipeline_started",
            extra={
                "pipeline_run_id": str(pipeline_run_tracker.pipeline_run_id)
                if pipeline_run_tracker.pipeline_run_id is not None
                else None,
                "prefect_flow_run_id": pipeline_run_tracker.prefect_flow_run_id,
                "pipeline_name": pipeline_run_tracker.pipeline_name,
                "project_id": str(resolved_project_id),
                "status": PipelineRunStatus.RUNNING.value,
            },
        )

        resolved_target_url_ids = [UUID(value) if isinstance(value, str) else value for value in targeted_url_ids] if targeted_url_ids else None
        if not llm_only:
            if resolved_target_url_ids:
                pipeline_run_tracker.mark_stage_skipped(PipelineStageName.DISCOVERY, reason="Skipped for targeted URL analysis")
            else:
                await pipeline_run_tracker.run_stage(
                    PipelineStageName.DISCOVERY,
                    lambda: sitemap_flow(
                    project_id=resolved_project_id,
                    sitemap_url=resolved_sitemap_url or None,
                    seed_url=resolved_seed_url,
                    max_discovered_urls=discovery_limit,
                    process_pdfs=False,
                    crawl_config_override=crawl_config_override,
                    ),
                )

            await pipeline_run_tracker.run_stage(
                PipelineStageName.HTML_CRAWL,
                lambda: worker_flow(project_id=resolved_project_id, limit=worker_limit, url_ids=resolved_target_url_ids),
            )

            if process_pdfs:
                await pipeline_run_tracker.run_stage(
                    PipelineStageName.PDF_PROCESSING,
                    lambda: pdf_processing_flow(
                        project_id=resolved_project_id,
                        seed_url=resolved_seed_url,
                        max_pdf_documents=max_pdf_documents,
                        pdf_batch_size=pdf_batch_size,
                        crawl_config_override=crawl_config_override,
                        url_ids=resolved_target_url_ids,
                    ),
                )
            else:
                pipeline_run_tracker.mark_stage_skipped(
                    PipelineStageName.PDF_PROCESSING,
                    reason="PDF processing disabled by run configuration",
                )

            await pipeline_run_tracker.run_stage(
                PipelineStageName.PAGE_AUDIT,
                lambda: page_audit_flow(
                    project_id=resolved_project_id,
                    pipeline_run_id=pipeline_run_tracker.pipeline_run_id,
                    url_ids=resolved_target_url_ids,
                ),
            )

        else:
            for skipped_stage in (
                PipelineStageName.DISCOVERY,
                PipelineStageName.HTML_CRAWL,
                PipelineStageName.PDF_PROCESSING,
                PipelineStageName.PAGE_AUDIT,
            ):
                pipeline_run_tracker.mark_stage_skipped(
                    skipped_stage,
                    reason="Skipped for LLM-only run",
                )

        requested_scope_url_ids = resolved_target_url_ids
        if requested_scope_url_ids is None and url_ids is not None:
            requested_scope_url_ids = [UUID(value) if isinstance(value, str) else value for value in url_ids]
        scoped_url_ids = _resolve_analysis_scope(
            project_id=resolved_project_id,
            limit=ai_limit,
            url_ids=requested_scope_url_ids,
        )

        if run_ai:
            html_result = await pipeline_run_tracker.run_stage(
                PipelineStageName.LLM_EVALUATION,
                lambda: page_level_geo_evaluation_flow(
                    project_id=resolved_project_id,
                    limit=ai_limit,
                    force=force_ai,
                    url_ids=scoped_url_ids,
                    pipeline_run_id=pipeline_run_tracker.pipeline_run_id,
                    html_llm_page_batch_size=html_llm_page_batch_size,
                ),
            )
            if isinstance(html_result, dict) and html_result.get("skipped") is True:
                reason = str(html_result.get("skip_reason") or "HTML LLM evaluation skipped")
                for skipped_stage in (
                    PipelineStageName.PDF_LLM_EVALUATION,
                    PipelineStageName.PAGE_CONTENT_AGGREGATION,
                    PipelineStageName.PROJECT_CONTENT_AGGREGATION,
                    PipelineStageName.COMPARISON_REPORT,
                ):
                    pipeline_run_tracker.mark_stage_skipped(skipped_stage, reason=reason)
            elif not scoped_url_ids:
                for skipped_stage in (
                    PipelineStageName.PDF_LLM_EVALUATION,
                    PipelineStageName.PAGE_CONTENT_AGGREGATION,
                    PipelineStageName.PROJECT_CONTENT_AGGREGATION,
                    PipelineStageName.COMPARISON_REPORT,
                ):
                    pipeline_run_tracker.mark_stage_skipped(
                        skipped_stage,
                        reason="No eligible URLs in the analysis scope",
                    )
            else:
                await pipeline_run_tracker.run_stage(
                    PipelineStageName.PDF_LLM_EVALUATION,
                    lambda: project_pdf_geo_evaluation_flow(
                        project_id=resolved_project_id,
                        url_ids=scoped_url_ids,
                        force=force_ai,
                        pipeline_run_id=pipeline_run_tracker.pipeline_run_id,
                        pdf_batch_size=pdf_batch_size,
                    ),
                )
                page_aggregation = await pipeline_run_tracker.run_stage(
                    PipelineStageName.PAGE_CONTENT_AGGREGATION,
                    lambda: page_content_aggregation_flow(
                        project_id=resolved_project_id,
                        url_ids=scoped_url_ids,
                        force=force_ai,
                        pipeline_run_id=pipeline_run_tracker.pipeline_run_id,
                        page_aggregation_batch_size=page_aggregation_batch_size,
                    ),
                )
                page_evaluation_ids = _latest_project_page_evaluation_ids(resolved_project_id) if resolved_target_url_ids else _evaluation_ids(page_aggregation)
                project_aggregation = await pipeline_run_tracker.run_stage(
                    PipelineStageName.PROJECT_CONTENT_AGGREGATION,
                    lambda: project_content_aggregation_flow(
                        project_id=resolved_project_id,
                        page_evaluation_run_ids=page_evaluation_ids,
                        force=force_ai,
                        pipeline_run_id=pipeline_run_tracker.pipeline_run_id,
                    ),
                )
                await pipeline_run_tracker.run_stage(
                    PipelineStageName.COMPARISON_REPORT,
                    lambda: _build_comparison_report(
                        project_id=resolved_project_id,
                        pipeline_run_id=pipeline_run_tracker.pipeline_run_id,
                        aggregation=_coerce_metrics(project_aggregation),
                    ),
                )
        else:
            for skipped_stage in (
                PipelineStageName.LLM_EVALUATION,
                PipelineStageName.PDF_LLM_EVALUATION,
                PipelineStageName.PAGE_CONTENT_AGGREGATION,
                PipelineStageName.PROJECT_CONTENT_AGGREGATION,
                PipelineStageName.COMPARISON_REPORT,
            ):
                pipeline_run_tracker.mark_stage_skipped(
                    skipped_stage,
                    reason="LLM evaluation disabled by run configuration",
                )

        pipeline_run_tracker.mark_succeeded()
        logger.info(
            "geolyse_pipeline_completed",
            extra={
                "pipeline_run_id": str(pipeline_run_tracker.pipeline_run_id)
                if pipeline_run_tracker.pipeline_run_id is not None
                else None,
                "prefect_flow_run_id": pipeline_run_tracker.prefect_flow_run_id,
                "pipeline_name": pipeline_run_tracker.pipeline_name,
                "project_id": str(resolved_project_id),
                "status": PipelineRunStatus.SUCCEEDED.value,
            },
        )
    except Exception as exc:
        logger.exception(
            "geolyse_pipeline_failed",
            extra={
                "pipeline_run_id": str(pipeline_run_tracker.pipeline_run_id)
                if pipeline_run_tracker.pipeline_run_id is not None
                else None,
                "prefect_flow_run_id": pipeline_run_tracker.prefect_flow_run_id,
                "pipeline_name": pipeline_run_tracker.pipeline_name,
                "error_type": sanitized_pipeline_exception_type(exc),
            },
        )
        pipeline_run_tracker.mark_failed(exc)
        raise
    finally:
        if heartbeat_task is not None:
            heartbeat_task.cancel()
            with suppress(asyncio.CancelledError):
                await heartbeat_task


class PipelineRunTracker:
    def __init__(
        self,
        pipeline_run_id: UUID | str | None,
        pipeline_name: str,
        prefect_flow_run_id: str | None,
    ) -> None:
        self.pipeline_run_id = _parse_pipeline_run_id(pipeline_run_id)
        self.pipeline_name = pipeline_name
        self.prefect_flow_run_id = prefect_flow_run_id

    def mark_running(self) -> None:
        self._transition(PipelineRunStatus.RUNNING)

    def mark_succeeded(self) -> None:
        self._transition(PipelineRunStatus.SUCCEEDED)
        if self.pipeline_run_id is not None:
            deliver_pipeline_completion_notification(self.pipeline_run_id)

    def mark_failed(self, exc: BaseException) -> None:
        if self.pipeline_run_id is None:
            return

        with get_session() as session:
            pipeline_run = self._find_pipeline_run(session=session)
            # Cancellation owns the application state once its intent is durable. Prefect's
            # terminal state will resolve CANCELLING through the reconciler.
            if pipeline_run.status in {
                PipelineRunStatus.CANCELLING,
                PipelineRunStatus.CANCELLED,
            }:
                return
            PipelineRunRepository.record_failure(
                session=session,
                pipeline_run=pipeline_run,
                error_type=sanitized_pipeline_exception_type(exc),
                error_message=sanitized_pipeline_exception_message(exc),
            )

    def heartbeat(self) -> None:
        if self.pipeline_run_id is None:
            return
        with get_session() as session:
            pipeline_run = self._find_pipeline_run(session=session)
            PipelineRunRepository.record_heartbeat(session=session, pipeline_run=pipeline_run)

    async def heartbeat_loop(self, interval_seconds: int | None = None) -> None:
        interval = interval_seconds or _positive_env_int("PIPELINE_HEARTBEAT_SECONDS", 60)
        while True:
            await asyncio.sleep(interval)
            self.heartbeat()

    async def run_stage(
        self,
        stage_name: PipelineStageName,
        operation: Callable[[], Any | Awaitable[Any]],
    ) -> Any:
        if self.pipeline_run_id is None:
            result = operation()
            return await result if inspect.isawaitable(result) else result

        with get_session() as session:
            pipeline_run = self._find_pipeline_run(session=session)
            self._ensure_executable(pipeline_run)
            PipelineRunRepository.record_heartbeat(session=session, pipeline_run=pipeline_run)
            stage = PipelineRunRepository.start_stage(
                session=session,
                pipeline_run=pipeline_run,
                stage_name=stage_name.value,
                prefect_flow_run_id=self.prefect_flow_run_id,
            )
            stage_id = stage.id
        get_run_logger().info(
            "pipeline_stage_started",
            extra={
                "pipeline_run_id": str(self.pipeline_run_id),
                "stage_name": stage_name.value,
            },
        )

        try:
            result = operation()
            if inspect.isawaitable(result):
                result = await result
            metrics = _coerce_metrics(result, stage_name=stage_name)
            if metrics.get("skipped") is True:
                reason = str(metrics.get("skip_reason") or f"{stage_name.value} was skipped")
                with get_session() as session:
                    pipeline_run = self._find_pipeline_run(session=session)
                    stage = _find_stage(session=session, stage_id=stage_id)
                    PipelineRunRepository.skip_stage(
                        session=session,
                        pipeline_run=pipeline_run,
                        stage=stage,
                        reason=reason,
                        metrics=metrics,
                    )
                    _apply_run_metrics(
                        session=session,
                        pipeline_run=pipeline_run,
                        stage_name=stage_name,
                        metrics=metrics,
                    )
                get_run_logger().warning(
                    "pipeline_stage_skipped",
                    extra={
                        "pipeline_run_id": str(self.pipeline_run_id),
                        "stage_name": stage_name.value,
                        "reason": reason,
                    },
                )
                return result

            _validate_stage_outcome(stage_name=stage_name, metrics=metrics)
            error_count = _stage_error_count(stage_name=stage_name, metrics=metrics)
            with get_session() as session:
                pipeline_run = self._find_pipeline_run(session=session)
                stage = _find_stage(session=session, stage_id=stage_id)
                PipelineRunRepository.complete_stage(
                    session=session,
                    pipeline_run=pipeline_run,
                    stage=stage,
                    metrics=metrics,
                    error_count=error_count,
                )
                _apply_run_metrics(
                    session=session,
                    pipeline_run=pipeline_run,
                    stage_name=stage_name,
                    metrics=metrics,
                )
            get_run_logger().info(
                "pipeline_stage_completed",
                extra={
                    "pipeline_run_id": str(self.pipeline_run_id),
                    "stage_name": stage_name.value,
                    "metrics": metrics,
                    "error_count": error_count,
                },
            )
            return result
        except Exception as exc:
            with get_session() as session:
                pipeline_run = self._find_pipeline_run(session=session)
                stage = _find_stage(session=session, stage_id=stage_id)
                PipelineRunRepository.fail_stage(
                    session=session,
                    pipeline_run=pipeline_run,
                    stage=stage,
                    failure_reason=sanitized_pipeline_exception_message(exc),
                )
            get_run_logger().exception(
                "pipeline_stage_failed",
                extra={
                    "pipeline_run_id": str(self.pipeline_run_id),
                    "stage_name": stage_name.value,
                    "error_type": sanitized_pipeline_exception_type(exc),
                },
            )
            raise

    def mark_stage_skipped(self, stage_name: PipelineStageName, reason: str) -> None:
        if self.pipeline_run_id is None:
            return
        with get_session() as session:
            pipeline_run = self._find_pipeline_run(session=session)
            self._ensure_executable(pipeline_run)
            stage = PipelineRunRepository.start_stage(
                session=session,
                pipeline_run=pipeline_run,
                stage_name=stage_name.value,
                prefect_flow_run_id=self.prefect_flow_run_id,
            )
            PipelineRunRepository.skip_stage(
                session=session,
                pipeline_run=pipeline_run,
                stage=stage,
                reason=reason,
            )

    def _transition(
        self,
        status: PipelineRunStatus,
    ) -> None:
        if self.pipeline_run_id is None:
            return

        with get_session() as session:
            pipeline_run = self._find_pipeline_run(session=session)
            previous_status = pipeline_run.status

            if status in {PipelineRunStatus.RUNNING, PipelineRunStatus.SUCCEEDED}:
                self._ensure_transition_allowed(pipeline_run, status)

            if self.prefect_flow_run_id is not None and pipeline_run.prefect_flow_run_id is None:
                PipelineRunRepository.attach_prefect_flow_run_id(
                    session=session,
                    pipeline_run=pipeline_run,
                    prefect_flow_run_id=self.prefect_flow_run_id,
                )

            PipelineRunRepository.transition_status(
                session=session,
                pipeline_run=pipeline_run,
                new_status=status,
            )

            get_run_logger().info(
                "pipeline_run_status_transitioned",
                extra={
                    "pipeline_run_id": str(pipeline_run.id),
                    "prefect_flow_run_id": pipeline_run.prefect_flow_run_id,
                    "pipeline_name": pipeline_run.pipeline_name,
                    "previous_status": previous_status.value,
                    "new_status": status.value,
                },
            )

    @staticmethod
    def _ensure_executable(pipeline_run: PipelineRun) -> None:
        if pipeline_run.status in {
            PipelineRunStatus.CANCELLING,
            PipelineRunStatus.CANCELLED,
        }:
            raise asyncio.CancelledError(
                f"Pipeline run {pipeline_run.id} has a durable cancellation request"
            )
        if pipeline_run.status != PipelineRunStatus.RUNNING:
            raise RuntimeError(
                f"Pipeline run {pipeline_run.id} is no longer executable: "
                f"{pipeline_run.status.value}"
            )

    @staticmethod
    def _ensure_transition_allowed(
        pipeline_run: PipelineRun,
        target_status: PipelineRunStatus,
    ) -> None:
        if pipeline_run.status in {
            PipelineRunStatus.CANCELLING,
            PipelineRunStatus.CANCELLED,
        }:
            raise asyncio.CancelledError(
                f"Pipeline run {pipeline_run.id} has a durable cancellation request"
            )
        if target_status == PipelineRunStatus.RUNNING and pipeline_run.status in {
            PipelineRunStatus.PENDING_SUBMISSION,
            PipelineRunStatus.QUEUED,
            PipelineRunStatus.RUNNING,
        }:
            return
        if target_status == PipelineRunStatus.SUCCEEDED and pipeline_run.status in {
            PipelineRunStatus.RUNNING,
            PipelineRunStatus.SUCCEEDED,
        }:
            return
        raise RuntimeError(
            f"Pipeline run {pipeline_run.id} cannot transition from "
            f"{pipeline_run.status.value} to {target_status.value}"
        )

    def _find_pipeline_run(
        self,
        session: Session,
    ) -> PipelineRun:
        if self.pipeline_run_id is None:
            raise RuntimeError("pipeline_run_id is required")

        pipeline_run = PipelineRunRepository.find_by_id(
            session=session,
            entity_id=self.pipeline_run_id,
        )

        if pipeline_run is None:
            raise ValueError(f"Pipeline run not found: {self.pipeline_run_id}")

        return pipeline_run


def _parse_pipeline_run_id(value: UUID | str | None) -> UUID | None:
    if value is None:
        return None

    if isinstance(value, UUID):
        return value

    return UUID(value)


def _positive_env_int(name: str, default: int) -> int:
    try:
        return max(1, int(os.getenv(name, str(default))))
    except ValueError:
        return default


def _current_prefect_flow_run_id() -> str | None:
    try:
        from prefect.runtime import flow_run as runtime_flow_run
    except Exception:
        return None

    flow_run_id = getattr(runtime_flow_run, "id", None)
    if flow_run_id is None:
        return None

    return str(flow_run_id)


def _load_project(project_id: UUID) -> Project:
    with get_session() as session:
        project = ProjectRepository.find_by_id(session=session, entity_id=project_id)
        if project is None:
            raise ValueError(f"Project not found: {project_id}")
        session.expunge(project)
        return project


def _find_stage(session: Session, stage_id: UUID):
    from packages.core.db.models.PipelineRunStage import PipelineRunStage

    stage = session.get(PipelineRunStage, stage_id)
    if stage is None:
        raise RuntimeError(f"Pipeline stage not found: {stage_id}")
    return stage


def _coerce_metrics(
    result: Any,
    stage_name: PipelineStageName | None = None,
) -> dict[str, Any]:
    if result is None:
        return {}
    if isinstance(result, dict):
        return cast(dict[str, Any], _json_safe(result))
    if isinstance(result, list):
        completed = sum(1 for item in result if item.get("status") == "completed")
        partial = sum(1 for item in result if item.get("status") == "partial")
        failed = sum(1 for item in result if item.get("status") == "failed")
        waiting = sum(1 for item in result if item.get("status") == "waiting_for_inputs")
        reused = sum(1 for item in result if item.get("reused") is True)
        first = result[0] if result else {}
        costs = [
            Decimal(str(item["estimated_cost"])) for item in result if item.get("estimated_cost")
        ]
        metrics = {
            "input_count": len(result),
            "completed_count": completed,
            "partial_count": partial,
            "failed_count": failed,
            "waiting_count": waiting,
            "reused_count": reused,
            "retry_count": sum(int(item.get("retry_count") or 0) for item in result),
            "provider": first.get("provider"),
            "model": first.get("model"),
            "input_tokens": sum(int(item.get("input_tokens") or 0) for item in result),
            "output_tokens": sum(int(item.get("output_tokens") or 0) for item in result),
            "thinking_tokens": sum(int(item.get("thinking_tokens") or 0) for item in result),
            "total_tokens": sum(int(item.get("total_tokens") or 0) for item in result),
            "estimated_cost": str(sum(costs, Decimal("0"))) if costs else None,
            "cost_currency": "USD" if costs else None,
        }
        if stage_name == PipelineStageName.PDF_LLM_EVALUATION:
            metrics.update(
                selected_pdf_count=len(result),
                completed_pdf_count=completed,
                partial_pdf_count=partial,
                failed_pdf_count=failed,
                waiting_pdf_count=waiting,
            )
        elif stage_name == PipelineStageName.PAGE_CONTENT_AGGREGATION:
            metrics.update(
                page_count=len(result),
                completed_page_count=completed,
                partial_page_count=partial,
                failed_page_count=failed,
                waiting_page_count=waiting,
                page_metrics=result,
            )
        elif stage_name == PipelineStageName.LLM_EVALUATION:
            metrics.update(
                page_count=len(result),
                completed_page_count=completed,
                partial_page_count=partial,
                failed_page_count=failed,
                waiting_page_count=waiting,
                selected_page_count=len(result),
                attempted_page_count=completed + partial + failed,
                page_metrics=result,
            )
        else:
            metrics.update(
                page_count=len(result),
                completed_page_count=completed,
                partial_page_count=partial,
                failed_page_count=failed,
                waiting_page_count=waiting,
            )
        return cast(dict[str, Any], _json_safe(metrics))
    values = getattr(result, "__dict__", None)
    if isinstance(values, dict):
        return cast(
            dict[str, Any],
            _json_safe(
                {
                    key: value.value if hasattr(value, "value") else value
                    for key, value in values.items()
                }
            ),
        )
    return {"result": str(result)}


def _json_safe(value: Any) -> Any:
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, UUID):
        return str(value)
    if isinstance(value, dict):
        return {
            str(key.value if hasattr(key, "value") else key): _json_safe(item)
            for key, item in value.items()
        }
    if isinstance(value, (list, tuple, set)):
        return [_json_safe(item) for item in value]
    if hasattr(value, "value"):
        return _json_safe(value.value)
    if hasattr(value, "__dict__"):
        return _json_safe(value.__dict__)
    return str(value)


def _stage_error_count(stage_name: PipelineStageName, metrics: dict[str, Any]) -> int:
    if stage_name == PipelineStageName.HTML_CRAWL:
        return int(metrics.get("failed_url_count") or 0)
    if stage_name == PipelineStageName.PDF_PROCESSING:
        return int(metrics.get("terminal_failed_pdf_count") or 0)
    if stage_name == PipelineStageName.LLM_EVALUATION:
        return int(metrics.get("failed_page_count") or 0) + int(
            metrics.get("partial_page_count") or 0
        )
    if stage_name == PipelineStageName.PDF_LLM_EVALUATION:
        return int(metrics.get("failed_pdf_count") or 0) + int(
            metrics.get("partial_pdf_count") or 0
        ) + int(metrics.get("waiting_pdf_count") or 0)
    if stage_name == PipelineStageName.PAGE_CONTENT_AGGREGATION:
        return int(metrics.get("failed_page_count") or 0) + int(
            metrics.get("waiting_page_count") or 0
        )
    if stage_name == PipelineStageName.PROJECT_CONTENT_AGGREGATION:
        return int(metrics.get("status") in {"failed", "waiting_for_inputs"})
    return 0


def _validate_stage_outcome(stage_name: PipelineStageName, metrics: dict[str, Any]) -> None:
    if (
        stage_name == PipelineStageName.HTML_CRAWL
        and int(metrics.get("selected_url_count") or 0) > 0
        and int(metrics.get("processed_url_count") or 0) == 0
    ):
        raise RuntimeError("HTML crawl failed for every selected URL")
    # LLM/provider failures are persisted as failed/waiting inputs. The following
    # aggregation stages must still run so the report can finish with report_ready=false
    # instead of leaving the whole pipeline failed or indefinitely open.


def _apply_run_metrics(
    session: Session,
    pipeline_run: PipelineRun,
    stage_name: PipelineStageName,
    metrics: dict[str, Any],
) -> None:
    values: dict[str, Any] = {}
    if stage_name == PipelineStageName.DISCOVERY:
        values["urls_discovered"] = int(metrics.get("discovered_url_count") or 0)
    elif stage_name == PipelineStageName.HTML_CRAWL:
        values["urls_processed"] = int(metrics.get("processed_url_count") or 0)
    elif stage_name == PipelineStageName.PDF_PROCESSING:
        values["pdfs_discovered"] = int(metrics.get("discovered_pdf_count") or 0)
        values["pdfs_parsed"] = int(metrics.get("parsed_pdf_count") or 0)
    elif stage_name == PipelineStageName.LLM_EVALUATION:
        values.update(
            pages_sent_to_llm=int(
                metrics.get("attempted_page_count", metrics.get("page_count")) or 0
            ),
            provider=metrics.get("provider"),
            model=metrics.get("model"),
            input_tokens=int(metrics.get("input_tokens") or 0),
            output_tokens=int(metrics.get("output_tokens") or 0),
            thinking_tokens=int(metrics.get("thinking_tokens") or 0),
            total_tokens=int(metrics.get("total_tokens") or 0),
            estimated_cost=Decimal(str(metrics["estimated_cost"]))
            if metrics.get("estimated_cost") is not None
            else None,
            cost_currency=metrics.get("cost_currency"),
        )
    elif stage_name in {
        PipelineStageName.PDF_LLM_EVALUATION,
        PipelineStageName.PAGE_CONTENT_AGGREGATION,
        PipelineStageName.PROJECT_CONTENT_AGGREGATION,
    }:
        values.update(
            provider=metrics.get("provider"),
            model=metrics.get("model"),
            input_tokens=pipeline_run.input_tokens + int(metrics.get("input_tokens") or 0),
            output_tokens=pipeline_run.output_tokens + int(metrics.get("output_tokens") or 0),
            thinking_tokens=pipeline_run.thinking_tokens + int(metrics.get("thinking_tokens") or 0),
            total_tokens=pipeline_run.total_tokens + int(metrics.get("total_tokens") or 0),
            estimated_cost=(pipeline_run.estimated_cost or Decimal("0"))
            + Decimal(str(metrics.get("estimated_cost") or "0")),
            cost_currency=metrics.get("cost_currency") or pipeline_run.cost_currency,
        )
    elif stage_name == PipelineStageName.COMPARISON_REPORT:
        values["result_summary"] = metrics
    elif stage_name == PipelineStageName.FORMAL_REPORT_GENERATION:
        values.update(
            provider=metrics.get("provider"),
            model=metrics.get("model"),
            input_tokens=int(metrics.get("input_tokens") or 0),
            output_tokens=int(metrics.get("output_tokens") or 0),
            thinking_tokens=int(metrics.get("thinking_tokens") or 0),
            total_tokens=int(metrics.get("total_tokens") or 0),
            estimated_cost=Decimal(str(metrics["estimated_cost"]))
            if metrics.get("estimated_cost") is not None
            else None,
            cost_currency=metrics.get("cost_currency"),
            result_summary={"formal_report_id": metrics.get("report_id"), "status": metrics.get("status")},
        )
    PipelineRunRepository.update_metrics(session=session, pipeline_run=pipeline_run, **values)


def _resolve_analysis_scope(
    *,
    project_id: UUID,
    limit: int,
    url_ids: list[UUID] | None,
) -> list[UUID]:
    with get_session() as session:
        return resolve_analysis_scope(
            session,
            project_id=project_id,
            limit=limit,
            url_ids=url_ids,
        )


def _latest_project_page_evaluation_ids(project_id: UUID) -> list[UUID]:
    """Keep a targeted refresh from narrowing the project-level score to one page."""
    with get_session() as session:
        rows = session.scalars(
            select(PageContentEvaluationRun)
            .join(URL, URL.id == PageContentEvaluationRun.url_id)
            .where(PageContentEvaluationRun.project_id == project_id)
            .where(PageContentEvaluationRun.status.in_(("completed", "partial")))
            .order_by(PageContentEvaluationRun.url_id, PageContentEvaluationRun.finished_at.desc().nullslast(), PageContentEvaluationRun.updated_at.desc())
        ).all()
        latest_by_url: dict[UUID, UUID] = {}
        for row in rows:
            latest_by_url.setdefault(row.url_id, row.id)
        return list(latest_by_url.values())


def _evaluation_ids(result: Any) -> list[UUID]:
    if not isinstance(result, list):
        return []
    evaluation_ids: list[UUID] = []
    for item in result:
        value = item.get("evaluation_run_id") if isinstance(item, dict) else None
        if isinstance(value, str):
            evaluation_ids.append(UUID(value))
    return evaluation_ids


def _build_comparison_report(
    project_id: UUID,
    pipeline_run_id: UUID | None,
    aggregation: dict[str, Any],
) -> dict[str, Any]:
    previous_summary: dict[str, Any] = {}
    if pipeline_run_id is not None:
        with get_session() as session:
            previous = session.scalar(
                select(PipelineRun)
                .where(PipelineRun.project_id == project_id)
                .where(PipelineRun.id != pipeline_run_id)
                .where(PipelineRun.status == PipelineRunStatus.SUCCEEDED)
                .order_by(PipelineRun.completed_at.desc())
                .limit(1)
            )
            if previous is not None:
                previous_summary = previous.result_summary or {}
    previous_aggregation = previous_summary.get("aggregation", {})
    deltas = {
        key: int(value) - int(previous_aggregation.get(key, 0))
        for key, value in aggregation.items()
        if isinstance(value, int)
    }
    return {
        "aggregation": aggregation,
        "comparison_to_previous_run": deltas,
        "report_ready": aggregation.get("status") == "completed"
        or aggregation.get("report_ready") is True,
    }
