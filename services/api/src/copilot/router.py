from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status

from packages.core.db.models.AdminUser import AdminUser
from services.api.src.auth.dependencies import get_current_admin
from services.api.src.copilot.schemas import (
    ConfirmActionInput, CopilotActionResultDto, CopilotConversationCreateDto,
    CopilotConversationDetailDto, CopilotConversationDto, CopilotConversationUpdateDto,
    CopilotMessageCreateDto, CopilotMessageDto,
)
from services.api.src.copilot.services import (
    CopilotActionError, CopilotNotFoundError, cancel_action, confirm_action, create_conversation,
    delete_conversation, get_conversation, list_conversations, post_message,
    update_conversation_summary,
)


router = APIRouter(prefix="/copilot", tags=["Copilot"])


@router.post("/conversations", response_model=CopilotConversationDto, status_code=status.HTTP_201_CREATED)
def post_conversation(payload: CopilotConversationCreateDto, admin: AdminUser = Depends(get_current_admin)) -> CopilotConversationDto:
    try:
        return create_conversation(_admin_id(admin), payload.project_id, payload.locale)
    except CopilotNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/conversations", response_model=list[CopilotConversationDto])
def get_conversations(limit: int = Query(50, ge=1, le=100), admin: AdminUser = Depends(get_current_admin)) -> list[CopilotConversationDto]:
    return list_conversations(_admin_id(admin), limit)


@router.get("/conversations/{conversation_id}", response_model=CopilotConversationDetailDto)
def get_conversation_endpoint(conversation_id: UUID, admin: AdminUser = Depends(get_current_admin)) -> CopilotConversationDetailDto:
    try:
        return get_conversation(_admin_id(admin), conversation_id)
    except CopilotNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.patch("/conversations/{conversation_id}", response_model=CopilotConversationDto)
def patch_conversation_endpoint(
    conversation_id: UUID,
    payload: CopilotConversationUpdateDto,
    admin: AdminUser = Depends(get_current_admin),
) -> CopilotConversationDto:
    try:
        return update_conversation_summary(_admin_id(admin), conversation_id, payload.summary)
    except CopilotNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except CopilotActionError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc


@router.delete("/conversations/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
def delete_conversation_endpoint(conversation_id: UUID, admin: AdminUser = Depends(get_current_admin)) -> Response:
    try:
        delete_conversation(_admin_id(admin), conversation_id)
    except CopilotNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/conversations/{conversation_id}/messages", response_model=CopilotMessageDto)
def post_conversation_message(conversation_id: UUID, payload: CopilotMessageCreateDto, admin: AdminUser = Depends(get_current_admin)) -> CopilotMessageDto:
    try:
        return post_message(
            _admin_id(admin),
            conversation_id,
            payload.content,
            page_context=payload.page_context,
        )
    except CopilotNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except CopilotActionError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.post("/pending-actions/{action_id}/confirm", response_model=CopilotActionResultDto)
def confirm_pending_action(
    action_id: UUID,
    payload: ConfirmActionInput | None = None,
    confirmation_token: str | None = Query(None),
    admin: AdminUser = Depends(get_current_admin),
) -> CopilotActionResultDto:
    token = (payload.confirmation_token if payload and payload.confirmation_token else None) or confirmation_token
    if not token:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="confirmation_token is required in request body or query parameter",
        )
    try:
        return confirm_action(_admin_id(admin), action_id, token)
    except CopilotNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except CopilotActionError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.post("/pending-actions/{action_id}/cancel", response_model=CopilotActionResultDto)
def cancel_pending_action(action_id: UUID, admin: AdminUser = Depends(get_current_admin)) -> CopilotActionResultDto:
    try:
        return cancel_action(_admin_id(admin), action_id)
    except CopilotNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except CopilotActionError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


def _admin_id(admin: AdminUser) -> UUID:
    return UUID(str(admin.id))
