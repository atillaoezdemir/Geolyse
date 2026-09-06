from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, Field


class CopilotConversationCreateDto(BaseModel):
    project_id: UUID | None = None
    locale: str = Field(default="en", min_length=2, max_length=8)


class CopilotPageContextDto(BaseModel):
    """Ephemeral frontend screen hint; authorization always comes from the conversation."""

    screen_type: str = Field(default="general", min_length=1, max_length=64)
    screen_title: str | None = Field(default=None, max_length=120)
    screen_param: str | None = Field(default=None, max_length=64)
    project_name: str | None = Field(default=None, max_length=160)


class CopilotMessageCreateDto(BaseModel):
    content: str = Field(min_length=1, max_length=4000)
    page_context: CopilotPageContextDto | None = None


class CopilotSourceDto(BaseModel):
    type: Literal["help_article", "project_data"]
    id: str | None = None
    title: str


class CopilotNavigationActionDto(BaseModel):
    id: str
    label: str
    href: str


class CopilotActionPreviewDto(BaseModel):
    title: str
    target: str
    changes: list[str] = Field(default_factory=list)
    impact: str
    reversible: bool
    may_start_processing: bool = False
    follow_up_href: str | None = None


class CopilotPendingActionDto(BaseModel):
    id: UUID
    action_type: str
    description: str
    expires_at: datetime
    confirmation_token: str
    status: str
    preview: CopilotActionPreviewDto | None = None


class CopilotMessageDto(BaseModel):
    id: UUID
    role: str
    content: str
    sources: list[CopilotSourceDto] = Field(default_factory=list)
    actions: list[CopilotNavigationActionDto] = Field(default_factory=list)
    suggested_prompts: list[str] = Field(default_factory=list)
    pending_action: CopilotPendingActionDto | None = None
    model: str | None = None
    input_tokens: int = 0
    output_tokens: int = 0
    total_tokens: int = 0
    estimated_cost: Decimal | None = None
    cost_currency: str | None = None
    created_at: datetime


class CopilotConversationDto(BaseModel):
    id: UUID
    project_id: UUID | None
    locale: str
    summary: str | None
    last_message_at: datetime | None
    expires_at: datetime
    created_at: datetime


class CopilotConversationDetailDto(CopilotConversationDto):
    messages: list[CopilotMessageDto] = Field(default_factory=list)


class CopilotActionResultDto(BaseModel):
    action_id: UUID
    status: str
    result: dict[str, Any] = Field(default_factory=dict)


class ConfirmActionInput(BaseModel):
    confirmation_token: str = Field(min_length=1)


class CopilotConversationUpdateDto(BaseModel):
    summary: str = Field(min_length=1, max_length=120)
