from __future__ import annotations

import json
import os
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Protocol
from uuid import UUID

import httpx
from prefect.deployments import run_deployment

from infra.db.session import get_session
from packages.core.db.models.PipelineRun import PipelineRun
from packages.core.db.repositories.PipelineRunRepository import PipelineRunRepository
from packages.core.db.repositories.ProjectRepository import ProjectRepository
from packages.core.logging import get_logger
from packages.core.pipeline_runs import (
    PipelineRunStageStatus,
    PipelineRunStatus,
    is_terminal_pipeline_run_status,
    sanitized_pipeline_exception_message,
    sanitized_pipeline_exception_type,
)
from services.api.src.pipelines.schemas import (
    PipelineRunCreateRequestDto,
    PipelineRunResponseDto,
    PipelineRunTriggerResponseDto,
)

logger = get_logger(__name__)

TriggerDeployment = Callable[..., Any]


class FlowRunLike(Protocol):
    id: object


class UnknownPipelineError(ValueError):
    pass


class PipelineTriggerError(RuntimeError):
    pass


class InvalidPipelineRequestError(ValueError):
    pass


class PipelineRunNotFoundError(ValueError):
    pass


class PipelineRunTerminalError(ValueError):
    pass


@dataclass(frozen=True)
class PipelineDefinition:
    pipeline_name: str
    deployment_env_var: str
    default_deployment_name: str

    @property
    def deployment_name(self) -> str:
        return os.getenv(self.deployment_env_var, self.default_deployment_name)


SUPPORTED_PIPELINES = {
    "project-analysis": PipelineDefinition(
        pipeline_name="project-analysis",
        deployment_env_var="PROJECT_ANALYSIS_DEPLOYMENT_NAME",
        default_deployment_name="project-analysis-flow/project-analysis",
    ),
    "geolyse-pipeline-flow": PipelineDefinition(
        pipeline_name="geolyse-pipeline-flow",
        deployment_env_var="GEOLYSE_PIPELINE_DEPLOYMENT_NAME",
        default_deployment_name="project-analysis-flow/project-analysis",
    ),
}


def trigger_pipeline_run(
    pipeline_name: str,
    request: PipelineRunCreateRequestDto,
    trigger_deployment: TriggerDeployment = run_deployment,
) -> PipelineRunTriggerResponseDto:
    pipeline = _get_supported_pipeline(pipeline_name)

    if request.project_id is None:
        raise InvalidPipelineRequestError("project_id is required for project analysis")

    if request.project_id is not None:
        with get_session() as session:
            if ProjectRepository.find_by_id(session=session, entity_id=request.project_id) is None:
                raise InvalidPipelineRequestError("Project not found")

    with get_session() as session:
        pipeline_run = PipelineRunRepository.create_queued(
            session=session,
            pipeline_name=pipeline.pipeline_name,
            project_id=request.project_id,
            config_snapshot=json.loads(request.json(exclude_none=True)),
        )
        pipeline_run_id = pipeline_run.id

    parameters = _build_flow_parameters(
        request=request,
        pipeline_run_id=pipeline_run_id,
    )

    try:
        flow_run = trigger_deployment(
            name=pipeline.deployment_name,
            parameters=parameters,
            timeout=0,
            as_subflow=False,
        )
        prefect_flow_run_id = str(_flow_run_id(flow_run))
    except Exception as exc:
        logger.exception(
            "prefect_pipeline_trigger_failed",
            extra={
                "pipeline_run_id": str(pipeline_run_id),
                "pipeline_name": pipeline.pipeline_name,
                "status": "FAILED",
                "error_type": sanitized_pipeline_exception_type(exc),
            },
        )
        _record_trigger_failure(
            pipeline_run_id=pipeline_run_id,
            exc=exc,
        )
        raise PipelineTriggerError("Could not trigger Prefect deployment") from exc

    with get_session() as session:
        stored_run = _find_pipeline_run_or_raise(
            session=session,
            pipeline_run_id=pipeline_run_id,
        )
        PipelineRunRepository.attach_prefect_flow_run_id(
            session=session,
            pipeline_run=stored_run,
            prefect_flow_run_id=prefect_flow_run_id,
        )

    with get_session() as session:
        stored_run = _find_pipeline_run_or_raise(
            session=session,
            pipeline_run_id=pipeline_run_id,
        )
        return PipelineRunTriggerResponseDto.from_model(stored_run)


def get_pipeline_run(
    run_id: UUID,
) -> PipelineRunResponseDto | None:
    with get_session() as session:
        pipeline_run = PipelineRunRepository.find_by_id(
            session=session,
            entity_id=run_id,
        )
        if pipeline_run is None:
            return None
        _sync_pipeline_run_from_prefect(session, pipeline_run)
        stages = PipelineRunRepository.find_stages(
            session=session,
            pipeline_run_id=pipeline_run.id,
        )

    return PipelineRunResponseDto.from_model(pipeline_run, stages=stages)


def get_project_pipeline_runs(
    project_id: UUID,
    limit: int = 20,
) -> list[PipelineRunResponseDto]:
    with get_session() as session:
        runs = PipelineRunRepository.find_by_project(
            session=session,
            project_id=project_id,
            limit=limit,
        )
        for run in runs:
            _sync_pipeline_run_from_prefect(session, run)
        return [
            PipelineRunResponseDto.from_model(
                pipeline_run,
                stages=PipelineRunRepository.find_stages(session, pipeline_run.id),
            )
            for pipeline_run in runs
        ]


def cancel_pipeline_run(
    run_id: UUID,
) -> PipelineRunResponseDto:
    with get_session() as session:
        pipeline_run = PipelineRunRepository.find_by_id(session, run_id)
        if pipeline_run is None:
            raise PipelineRunNotFoundError(f"Pipeline run not found: {run_id}")

        if is_terminal_pipeline_run_status(pipeline_run.status):
            raise PipelineRunTerminalError(
                f"Pipeline run is already in terminal state: {pipeline_run.status.value}"
            )

        # 1. Attempt to cancel in Prefect if prefect_flow_run_id is available
        if pipeline_run.prefect_flow_run_id:
            api_url = _get_prefect_api_url()
            try:
                with httpx.Client(timeout=3.0) as client:
                    client.post(
                        f"{api_url}/flow_runs/{pipeline_run.prefect_flow_run_id}/set_state",
                        json={
                            "state": {
                                "type": "CANCELLED",
                                "name": "Cancelled",
                                "message": "Cancelled by user from GEOlyse UI",
                            }
                        },
                    )
            except Exception as exc:
                logger.warning(
                    "prefect_cancel_request_failed",
                    extra={"error": str(exc), "pipeline_run_id": str(run_id)},
                )

        # 2. Transition DB state
        PipelineRunRepository.transition_status(
            session=session,
            pipeline_run=pipeline_run,
            new_status=PipelineRunStatus.CANCELLED,
        )

        # 3. Mark active stages as skipped/cancelled
        stages = PipelineRunRepository.find_stages(session, pipeline_run.id)
        for stage in stages:
            if stage.status == PipelineRunStageStatus.RUNNING:
                PipelineRunRepository.skip_stage(
                    session=session,
                    pipeline_run=pipeline_run,
                    stage=stage,
                    reason="Cancelled by user",
                )

        return PipelineRunResponseDto.from_model(pipeline_run, stages=stages)


def _get_prefect_api_url() -> str:
    return os.getenv("PREFECT_API_URL", "http://localhost:4200/api").rstrip("/")


def _sync_pipeline_run_from_prefect(
    session,
    pipeline_run: PipelineRun,
) -> None:
    if is_terminal_pipeline_run_status(pipeline_run.status) or not pipeline_run.prefect_flow_run_id:
        return

    api_url = _get_prefect_api_url()
    try:
        with httpx.Client(timeout=2.0) as client:
            resp = client.get(f"{api_url}/flow_runs/{pipeline_run.prefect_flow_run_id}")
            if resp.status_code == 404:
                # Orchestrator no longer has this flow run; mark it cancelled in GEOlyse
                PipelineRunRepository.transition_status(
                    session=session,
                    pipeline_run=pipeline_run,
                    new_status=PipelineRunStatus.CANCELLED,
                )
                for stage in PipelineRunRepository.find_stages(session, pipeline_run.id):
                    if stage.status == PipelineRunStageStatus.RUNNING:
                        PipelineRunRepository.skip_stage(
                            session=session,
                            pipeline_run=pipeline_run,
                            stage=stage,
                            reason="Cancelled / Flow not found in orchestrator",
                        )
                return

            if resp.status_code != 200:
                return

            data = resp.json()
            state_info = data.get("state") or {}
            state_type = str(state_info.get("type") or data.get("state_type") or "").upper()
            state_message = state_info.get("message")

            if state_type in {"CANCELLED", "CANCELLING", "PAUSED"}:
                PipelineRunRepository.transition_status(
                    session=session,
                    pipeline_run=pipeline_run,
                    new_status=PipelineRunStatus.CANCELLED,
                )
                for stage in PipelineRunRepository.find_stages(session, pipeline_run.id):
                    if stage.status == PipelineRunStageStatus.RUNNING:
                        PipelineRunRepository.skip_stage(
                            session=session,
                            pipeline_run=pipeline_run,
                            stage=stage,
                            reason="Cancelled via orchestrator",
                        )
            elif state_type in {"CRASHED", "FAILED"}:
                error_msg = state_message or f"Flow execution ended with {state_type}"
                PipelineRunRepository.record_failure(
                    session=session,
                    pipeline_run=pipeline_run,
                    error_type="PrefectExecutionError",
                    error_message=error_msg,
                )
                for stage in PipelineRunRepository.find_stages(session, pipeline_run.id):
                    if stage.status == PipelineRunStageStatus.RUNNING:
                        PipelineRunRepository.fail_stage(
                            session=session,
                            pipeline_run=pipeline_run,
                            stage=stage,
                            failure_reason=error_msg,
                        )
            elif state_type == "COMPLETED":
                PipelineRunRepository.transition_status(
                    session=session,
                    pipeline_run=pipeline_run,
                    new_status=PipelineRunStatus.SUCCEEDED,
                )
    except Exception as exc:
        logger.debug(
            "prefect_status_sync_failed",
            extra={"error": str(exc), "pipeline_run_id": str(pipeline_run.id)},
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
    parameters: dict[str, Any] = {
        "pipeline_run_id": str(pipeline_run_id),
    }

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
    }

    for key, value in optional_values.items():
        if value is not None:
            parameters[key] = value

    return parameters


def _flow_run_id(flow_run: FlowRunLike) -> object:
    flow_run_id = getattr(flow_run, "id", None)

    if flow_run_id is None:
        raise RuntimeError("Prefect did not return a flow run ID")

    return flow_run_id


def _find_pipeline_run_or_raise(
    session,
    pipeline_run_id: UUID,
) -> PipelineRun:
    pipeline_run = PipelineRunRepository.find_by_id(
        session=session,
        entity_id=pipeline_run_id,
    )

    if pipeline_run is None:
        raise RuntimeError(f"Pipeline run not found after creation: {pipeline_run_id}")

    return pipeline_run


def _record_trigger_failure(
    pipeline_run_id: UUID,
    exc: BaseException,
) -> None:
    with get_session() as session:
        pipeline_run = _find_pipeline_run_or_raise(
            session=session,
            pipeline_run_id=pipeline_run_id,
        )
        PipelineRunRepository.record_failure(
            session=session,
            pipeline_run=pipeline_run,
            error_type=sanitized_pipeline_exception_type(exc),
            error_message=sanitized_pipeline_exception_message(exc),
        )
