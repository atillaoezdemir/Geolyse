from __future__ import annotations

import enum
from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import DateTime, Enum as SqlEnum, ForeignKey, Index, JSON, String
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from packages.core.db.models.Base import BaseModel

if TYPE_CHECKING:
    from packages.core.db.models.CopilotConversation import CopilotConversation


class CopilotActionStatus(str, enum.Enum):
    OFFERED = "offered"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    EXPIRED = "expired"
    FAILED = "failed"
    SUCCEEDED = "succeeded"


class CopilotPendingAction(BaseModel):
    __tablename__ = "copilot_pending_actions"
    __table_args__ = (
        Index("ix_copilot_pending_actions_active", "status", "expires_at"),
        Index("ix_copilot_pending_actions_project", "project_id"),
    )

    conversation_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("copilot_conversations.id", ondelete="CASCADE"), nullable=False, index=True
    )
    admin_user_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("admin_users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    project_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"), nullable=True
    )
    action_type: Mapped[str] = mapped_column(String(80), nullable=False)
    status: Mapped[CopilotActionStatus] = mapped_column(
        SqlEnum(CopilotActionStatus, name="copilot_action_status_enum", native_enum=False,
                values_callable=lambda cls: [member.value for member in cls]), nullable=False,
        default=CopilotActionStatus.OFFERED
    )
    payload: Mapped[dict[str, object]] = mapped_column(JSON, nullable=False, default=dict)
    idempotency_key: Mapped[str] = mapped_column(String(160), nullable=False, unique=True)
    confirmation_token: Mapped[str] = mapped_column(String(96), nullable=False, unique=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    result_summary: Mapped[dict[str, object]] = mapped_column(JSON, nullable=False, default=dict)

    conversation: Mapped["CopilotConversation"] = relationship("CopilotConversation", back_populates="pending_actions")

