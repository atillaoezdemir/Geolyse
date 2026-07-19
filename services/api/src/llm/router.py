from __future__ import annotations

from typing import Union

from fastapi import APIRouter, Body, HTTPException

from packages.core.db.models.LLMStepRun import LLMStepRunMode
from services.api.src.llm.schemas import (
    CustomerInputsRequestDto,
    CustomerInputsResponseDto,
    DerivedVariablesResponseDto,
    LLMPagePreviewListResponseDto,
    LLMStepBatchExecutionResponseDto,
    LLMStepExecutionResponseDto,
    LLMStepExecutionRequestDto,
    LLMStepHistoryItemDto,
)
from services.api.src.llm.services import (
    execute_step,
    get_derived_variables,
    get_page_previews,
    get_step_history,
    save_customer_inputs,
)

router = APIRouter(prefix="/projects", tags=["Project LLM"])


@router.post(
    "/{project_id}/llm/customer-inputs",
    response_model=CustomerInputsResponseDto,
)
def upsert_customer_inputs(
    project_id: str,
    payload: CustomerInputsRequestDto,
) -> CustomerInputsResponseDto:
    response = save_customer_inputs(
        project_id=project_id,
        inputs=payload.inputs,
    )

    if response is None:
        raise HTTPException(status_code=404, detail="Project not found")

    return response


@router.get(
    "/{project_id}/llm/derived-variables",
    response_model=DerivedVariablesResponseDto,
)
def list_derived_variables(project_id: str) -> DerivedVariablesResponseDto:
    response = get_derived_variables(project_id=project_id)

    if response is None:
        raise HTTPException(status_code=404, detail="Project not found")

    return response


@router.get(
    "/{project_id}/llm-page-previews",
    response_model=LLMPagePreviewListResponseDto,
)
def list_page_previews(project_id: str) -> LLMPagePreviewListResponseDto:
    response = get_page_previews(project_id=project_id)

    if response is None:
        raise HTTPException(status_code=404, detail="Project not found")

    return response


@router.post(
    "/{project_id}/llm/steps/{criteria_code}",
    response_model=Union[LLMStepExecutionResponseDto, LLMStepBatchExecutionResponseDto],
)
def start_llm_step(
    project_id: str,
    criteria_code: str,
    mode: LLMStepRunMode = LLMStepRunMode.AGGREGATE,
    payload: LLMStepExecutionRequestDto | None = Body(default=None),
) -> Union[LLMStepExecutionResponseDto, LLMStepBatchExecutionResponseDto]:
    try:
        response = execute_step(
            project_id=project_id,
            criteria_code=criteria_code,
            mode=mode,
            request=payload,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    if response is None:
        raise HTTPException(status_code=404, detail="Project or criterion not found")

    return response


@router.get(
    "/{project_id}/llm/steps/history",
    response_model=list[LLMStepHistoryItemDto],
)
def list_step_history(project_id: str) -> list[LLMStepHistoryItemDto]:
    response = get_step_history(project_id=project_id)

    if response is None:
        raise HTTPException(status_code=404, detail="Project not found")

    return response
