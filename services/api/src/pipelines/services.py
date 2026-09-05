from __future__ import annotations

import json
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any
from uuid import UUID

from sqlalchemy.orm import Session

from infra.db.session import get_session
from packages.core.db.models.PipelineRun import PipelineRun
from packages.core.db.repositories.PipelineRunRepository import (
    PipelineRunCreationResult,
    PipelineRunRepository,
)
from packages.core.db.repositories.ProjectRepository import ProjectRepository
from packages.core.logging import get_logger
from packages.core.pipeline_orchestration.prefect_gateway import (
    PrefectFlowRunNotFound,
    TriggerDeployment,
    request_cancellation as request_prefect_cancellation,
    submit_deployment,
)
from packages.core.pipeline_runs import (
    PipelineRunCancellationReason,
    PipelineRunFailureCode,
    PipelineRunStatus,
    sanitized_pipeline_exception_type,
)
from services.api.src.pipelines.schemas import (
    PipelineRunCreateRequestDto,
    PipelineRunResponseDto,
    PipelineRunTriggerResponseDto,
)

logger = get_logger(__name__)


class UnknownPipelineError(ValueError):
    pass


class PipelineTriggerError(RuntimeError):
    """Compatibility exception; durable submission failures no longer raise it."""


class InvalidPipelineRequestError(ValueError):
    pass


class ActivePipelineRunConflictError(RuntimeError):
    def __init__(self, pipeline_run: PipelineRun) -> None:
        super().__init__("An active pipeline run already exists")
        self.pipeline_run = pipeline_run


class PipelineRunNotFoundError(LookupError):
    pass


class PipelineRunOperationConflictError(RuntimeError):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(message)
        self.code = code


class PipelineRunRetryBackoffError(RuntimeError):
    def __init__(self, retry_after_seconds: int) -> None:
        super().__init__("Pipeline run retry backoff has not elapsed")
        self.retry_after_seconds = max(1, retry_after_seconds)


@dataclass(frozen=True)
class PipelineDefinition:
    pipeline_name: str
    deployment_env_var: str
    default_deployment_name: str

    @property
    def deployment_name(self) -> str:
        return os.getenv(self.deployment_env_var, self.default_deployment_name)


@dataclass(frozen=True)
class PipelineRunMutationResult:
    response: PipelineRunTriggerResponseDto
    accepted: bool


PROJECT_ANALYSIS = PipelineDefinition(
    pipeline_name="project-analysis",
    deployment_env_var="PROJECT_ANALYSIS_DEPLOYMENT_NAME",
    default_deployment_name="project-analysis-flow/project-analysis",
)

SUPPORTED_PIPELINES = {
    "project-analysis": PROJECT_ANALYSIS,
    "geolyse-pipeline-flow": PROJECT_ANALYSIS,
}


def trigger_pipeline_run(
    pipeline_name: str,
    request: PipelineRunCreateRequestDto,
    trigger_deployment: TriggerDeployment | None = None,
    *,
    idempotency_key: str | None = None,
    triggered_by_user_id: UUID | None = None,
) -> PipelineRunTriggerResponseDto:
    pipeline = _get_supported_pipeline(pipeline_name)
    if request.project_id is None:
        raise InvalidPipelineRequestError("project_id is required for project analysis")

    with get_session() as session:
        project = ProjectRepository.find_by_id(session=session, entity_id=request.project_id)
        if project is None:
            raise InvalidPipelineRequestError("Project not found")
        request = request.copy(
            update={
                "worker_limit": request.worker_limit or project.worker_limit,
                "ai_limit": request.ai_limit or project.ai_limit,
            }
        )
        creation = create_pipeline_run_in_session(
            session=session,
            pipeline=pipeline,
            request=request,
            idempotency_key=idempotency_key,
            triggered_by_user_id=triggered_by_user_id,
        )

    if not creation.created and not creation.replayed:
        raise ActivePipelineRunConflictError(creation.pipeline_run)
    if creation.created:
        dispatch_pipeline_run(
            creation.pipeline_run.id,
            trigger_deployment=trigger_deployment,
        )

    with get_session() as session:
        stored_run = _find_pipeline_run_or_raise(session, creation.pipeline_run.id)
        disposition = "created" if creation.created else "replayed"
        return PipelineRunTriggerResponseDto.from_model(stored_run, disposition=disposition)


def create_pipeline_run_in_session(
    *,
    session: Session,
    pipeline: PipelineDefinition,
    request: PipelineRunCreateRequestDto,
    idempotency_key: str | None = None,
    triggered_by_user_id: UUID | None = None,
) -> PipelineRunCreationResult:
    if request.project_id is None:
        raise InvalidPipelineRequestError("project_id is required for project analysis")
    return PipelineRunRepository.create_pending_submission_atomic(
        session=session,
        pipeline_name=pipeline.pipeline_name,
        project_id=request.project_id,
        config_snapshot=json.loads(request.json(exclude_none=True)),
        idempotency_key=_normalize_idempotency_key(idempotency_key),
        triggered_by_user_id=triggered_by_user_id,
    )


def dispatch_pipeline_run(
    pipeline_run_id: UUID,
    *,
    trigger_deployment: TriggerDeployment | None = None,
) -> bool:
    with get_session() as session:
        pipeline_run = _find_pipeline_run_or_raise(
            session, pipeline_run_id, for_update=True
        )
        if not PipelineRunRepository.claim_submission(session, pipeline_run):
            return pipeline_run.prefect_flow_run_id is not None
        pipeline_name = pipeline_run.pipeline_name
        parameters = _build_flow_parameters(
            PipelineRunCreateRequestDto.parse_obj(pipeline_run.config_snapshot),
            pipeline_run.id,
        )

    pipeline = _get_supported_pipeline(pipeline_name)
    try:
        kwargs: dict[str, Any] = {}
        if trigger_deployment is not None:
            kwargs["trigger_deployment"] = trigger_deployment
        prefect_flow_run_id = submit_deployment(
            deployment_name=pipeline.deployment_name,
            pipeline_run_id=pipeline_run_id,
            parameters=parameters,
            **kwargs,
        )
    except Exception as exc:
        logger.exception(
            "prefect_pipeline_submission_deferred",
            extra={
                "pipeline_run_id": str(pipeline_run_id),
                "pipeline_name": pipeline_name,
                "error_type": sanitized_pipeline_exception_type(exc),
            },
        )
        with get_session() as session:
            stored_run = _find_pipeline_run_or_raise(
                session, pipeline_run_id, for_update=True
            )
            PipelineRunRepository.release_submission_claim(session, stored_run)
        return False

    with get_session() as session:
        stored_run = _find_pipeline_run_or_raise(
            session, pipeline_run_id, for_update=True
        )
        PipelineRunRepository.complete_submission(
            session, stored_run, prefect_flow_run_id
        )
        cancellation_needed = stored_run.status == PipelineRunStatus.CANCELLING

    logger.info(
        "prefect_pipeline_submission_succeeded",
        extra={
            "pipeline_run_id": str(pipeline_run_id),
            "prefect_flow_run_id": prefect_flow_run_id,
            "pipeline_name": pipeline_name,
        },
    )
    if cancellation_needed:
        _request_prefect_cancellation(pipeline_run_id, prefect_flow_run_id)
    return True


def cancel_pipeline_run(run_id: UUID) -> PipelineRunMutationResult:
    with get_session() as session:
        pipeline_run = PipelineRunRepository.find_by_id(session, run_id, for_update=True)
        if pipeline_run is None:
            raise PipelineRunNotFoundError("Pipeline run not found")
        previous_status = pipeline_run.status
        try:
            PipelineRunRepository.request_cancellation(
                session, pipeline_run, PipelineRunCancellationReason.USER
            )
        except ValueError as exc:
            raise PipelineRunOperationConflictError(
                "pipeline_run_not_cancellable", str(exc)
            ) from exc
        prefect_flow_run_id = pipeline_run.prefect_flow_run_id

    replay = previous_status in {
        PipelineRunStatus.CANCELLED,
        PipelineRunStatus.CANCELLING,
    }
    if prefect_flow_run_id and not replay:
        _request_prefect_cancellation(run_id, prefect_flow_run_id)

    with get_session() as session:
        pipeline_run = _find_pipeline_run_or_raise(session, run_id)
        response = PipelineRunTriggerResponseDto.from_model(
            pipeline_run, disposition="replayed" if replay else "created"
        )
    return PipelineRunMutationResult(response=response, accepted=not replay)


def retry_pipeline_run(run_id: UUID) -> PipelineRunMutationResult:
    now = datetime.now(timezone.utc)
    with get_session() as session:
        parent = PipelineRunRepository.find_by_id(session, run_id)
        if parent is None:
            raise PipelineRunNotFoundError("Pipeline run not found")
        retry_not_before = _as_utc(parent.retry_not_before)
        if retry_not_before and retry_not_before > now:
            seconds = int((retry_not_before - now).total_seconds())
            raise PipelineRunRetryBackoffError(seconds)
        try:
            creation = PipelineRunRepository.create_retry_attempt_atomic(
                session, run_id, now=now
            )
        except LookupError as exc:
            raise PipelineRunNotFoundError(str(exc)) from exc
        except RuntimeError as exc:
            raise PipelineRunRetryBackoffError(60) from exc
        except ValueError as exc:
            raise PipelineRunOperationConflictError(
                "pipeline_run_not_retryable", str(exc)
            ) from exc

    if not creation.created and not creation.replayed:
        raise ActivePipelineRunConflictError(creation.pipeline_run)
    if creation.created:
        dispatch_pipeline_run(creation.pipeline_run.id)

    with get_session() as session:
        child = _find_pipeline_run_or_raise(session, creation.pipeline_run.id)
        response = PipelineRunTriggerResponseDto.from_model(
            child, disposition="created" if creation.created else "replayed"
        )
    return PipelineRunMutationResult(response=response, accepted=creation.created)


def get_pipeline_run(run_id: UUID) -> PipelineRunResponseDto | None:
    with get_session() as session:
        pipeline_run = PipelineRunRepository.find_by_id(session, run_id)
        if pipeline_run is None:
            return None
        stages = PipelineRunRepository.find_stages(session, pipeline_run.id)
        return PipelineRunResponseDto.from_model(pipeline_run, stages=stages)


def get_project_pipeline_runs(
    project_id: UUID,
    limit: int = 20,
) -> list[PipelineRunResponseDto]:
    with get_session() as session:
        runs = PipelineRunRepository.find_by_project(session, project_id, limit)
        return [
            PipelineRunResponseDto.from_model(
                pipeline_run,
                stages=pipeline_run.stages,
            )
            for pipeline_run in runs
        ]


def _request_prefect_cancellation(pipeline_run_id: UUID, prefect_flow_run_id: str) -> None:
    try:
        request_prefect_cancellation(UUID(prefect_flow_run_id))
    except PrefectFlowRunNotFound:
        with get_session() as session:
            pipeline_run = _find_pipeline_run_or_raise(
                session, pipeline_run_id, for_update=True
            )
            if pipeline_run.status == PipelineRunStatus.CANCELLING:
                target = (
                    PipelineRunStatus.FAILED
                    if pipeline_run.cancellation_reason
                    == PipelineRunCancellationReason.STALE_TIMEOUT
                    else PipelineRunStatus.CANCELLED
                )
                PipelineRunRepository.transition_status(session, pipeline_run, target)
                if target == PipelineRunStatus.FAILED:
                    pipeline_run.failure_code = PipelineRunFailureCode.PREFECT_RUN_MISSING.value
    except Exception as exc:
        logger.warning(
            "prefect_pipeline_cancellation_deferred",
            extra={
                "pipeline_run_id": str(pipeline_run_id),
                "prefect_flow_run_id": prefect_flow_run_id,
                "error_type": sanitized_pipeline_exception_type(exc),
            },
        )


def _get_supported_pipeline(pipeline_name: str) -> PipelineDefinition:
    pipeline = SUPPORTED_PIPELINES.get(pipeline_name)
    if pipeline is None:
        raise UnknownPipelineError(f"Unsupported pipeline: {pipeline_name}")
    return pipeline


def _build_flow_parameters(
    request: PipelineRunCreateRequestDto,
    pipeline_run_id: UUID,
) -> dict[str, Any]:
    parameters: dict[str, Any] = {"pipeline_run_id": str(pipeline_run_id)}
    optional_values: dict[str, Any] = {
        "project_id": str(request.project_id) if request.project_id is not None else None,
        "sitemap_url": request.sitemap_url,
        "seed_url": request.seed_url,
        "domain": request.domain,
        "discovery_limit": request.discovery_limit,
        "worker_limit": request.worker_limit,
        "ai_limit": request.ai_limit,
        "run_ai": False if not request.run_ai else None,
        "force_ai": True if request.force_ai else None,
        "process_pdfs": False if not request.process_pdfs else None,
        "pdf_batch_size": request.pdf_batch_size,
        "llm_only": True if request.llm_only else None,
        "url_ids": [str(url_id) for url_id in request.url_ids] if request.url_ids else None,
        "targeted_url_ids": [str(url_id) for url_id in request.targeted_url_ids] if request.targeted_url_ids else None,
        "crawl_config_override": request.crawl_config_override,
    }
    parameters.update({key: value for key, value in optional_values.items() if value is not None})
    return parameters


def _find_pipeline_run_or_raise(
    session: Session,
    pipeline_run_id: UUID,
    *,
    for_update: bool = False,
) -> PipelineRun:
    pipeline_run = PipelineRunRepository.find_by_id(
        session, pipeline_run_id, for_update=for_update
    )
    if pipeline_run is None:
        raise PipelineRunNotFoundError(f"Pipeline run not found: {pipeline_run_id}")
    return pipeline_run


def _normalize_idempotency_key(value: str | None) -> str | None:
    if value is None:
        return None
    normalized = value.strip()
    if not normalized:
        raise InvalidPipelineRequestError("Idempotency-Key must not be blank")
    if len(normalized) > 128:
        raise InvalidPipelineRequestError("Idempotency-Key must be at most 128 characters")
    return normalized


def _as_utc(value: datetime | None) -> datetime | None:
    if value is None:
        return None
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)
