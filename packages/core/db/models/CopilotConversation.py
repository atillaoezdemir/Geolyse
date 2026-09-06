from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import DateTime, ForeignKey, Index, String, Text
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from packages.core.db.models.Base import BaseModel

if TYPE_CHECKING:
    from packages.core.db.models.AdminUser import AdminUser
    from packages.core.db.models.CopilotMessage import CopilotMessage
    from packages.core.db.models.CopilotPendingAction import CopilotPendingAction
    from packages.core.db.models.Project import Project


class CopilotConversation(BaseModel):
    __tablename__ = "copilot_conversations"
    __table_args__ = (
        Index("ix_copilot_conversations_admin_expires", "admin_user_id", "expires_at"),
        Index("ix_copilot_conversations_project", "project_id"),
    )

    admin_user_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("admin_users.id", ondelete="CASCADE"), nullable=False
    )
    project_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"), nullable=True
    )
    locale: Mapped[str] = mapped_column(String(8), nullable=False, default="en")
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    last_message_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    admin_user: Mapped["AdminUser"] = relationship("AdminUser")
    project: Mapped["Project | None"] = relationship("Project")
    messages: Mapped[list["CopilotMessage"]] = relationship(
        "CopilotMessage", back_populates="conversation", cascade="all, delete-orphan"
    )
    pending_actions: Mapped[list["CopilotPendingAction"]] = relationship(
        "CopilotPendingAction", back_populates="conversation", cascade="all, delete-orphan"
    )

