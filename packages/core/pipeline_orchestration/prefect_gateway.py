from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import datetime
from typing import Any, Protocol
from uuid import UUID

from prefect import get_client
from prefect.client.schemas.objects import StateType
from prefect.deployments import run_deployment
from prefect.exceptions import ObjectNotFound
from prefect.states import Cancelling
from prefect.utilities.asyncutils import run_async_in_new_loop


class FlowRunLike(Protocol):
    id: object


TriggerDeployment = Callable[..., Any]


class PrefectFlowRunNotFound(LookupError):
    pass


@dataclass(frozen=True)
class PrefectFlowRunSnapshot:
    id: UUID
    state_type: str
    state_name: str | None
    expected_start_time: datetime | None
    start_time: datetime | None
    end_time: datetime | None


def submit_deployment(
    *,
    deployment_name: str,
    pipeline_run_id: UUID,
    parameters: dict[str, Any],
    trigger_deployment: TriggerDeployment = run_deployment,
) -> str:
    flow_run = trigger_deployment(
        name=deployment_name,
        parameters=parameters,
        timeout=0,
        as_subflow=False,
        idempotency_key=f"pipeline-run:{pipeline_run_id}",
        flow_run_name=f"pipeline-run-{pipeline_run_id}",
        tags=[f"application-pipeline-run:{pipeline_run_id}"],
    )
    flow_run_id = getattr(flow_run, "id", None)
    if flow_run_id is None:
        raise RuntimeError("Prefect did not return a flow run ID")
    return str(flow_run_id)


def request_cancellation(flow_run_id: UUID) -> None:
    run_async_in_new_loop(_request_cancellation, flow_run_id)


async def _request_cancellation(flow_run_id: UUID) -> None:
    async with get_client() as client:
        try:
            result = await client.set_flow_run_state(flow_run_id, Cancelling())
        except ObjectNotFound as exc:
            raise PrefectFlowRunNotFound(str(flow_run_id)) from exc
    status = str(getattr(result, "status", ""))
    if status.upper().endswith("ABORT"):
        reason = getattr(getattr(result, "details", None), "reason", None)
        raise RuntimeError(reason or "Prefect rejected cancellation")


def read_flow_run(flow_run_id: UUID) -> PrefectFlowRunSnapshot:
    return run_async_in_new_loop(_read_flow_run, flow_run_id)


async def _read_flow_run(flow_run_id: UUID) -> PrefectFlowRunSnapshot:
    async with get_client() as client:
        try:
            flow_run = await client.read_flow_run(flow_run_id)
        except ObjectNotFound as exc:
            raise PrefectFlowRunNotFound(str(flow_run_id)) from exc
    state_type = flow_run.state_type
    if isinstance(state_type, StateType):
        state_value = state_type.value
    else:
        state_value = str(state_type or "UNKNOWN")
    return PrefectFlowRunSnapshot(
        id=flow_run.id,
        state_type=state_value,
        state_name=flow_run.state_name,
        expected_start_time=flow_run.expected_start_time,
        start_time=flow_run.start_time,
        end_time=flow_run.end_time,
    )


def normalize_prefect_state(snapshot: PrefectFlowRunSnapshot) -> str:
    state = snapshot.state_type.upper()
    if snapshot.state_name and snapshot.state_name.upper() == "LATE":
        return "LATE"
    return state


def active_prefect_states() -> Iterable[str]:
    return ("SCHEDULED", "PENDING", "LATE", "RUNNING", "CANCELLING", "PAUSED")
