from __future__ import annotations

import enum
from datetime import datetime
from uuid import UUID

from sqlalchemy import Index, Boolean, DateTime, Enum as SqlEnum, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from packages.core.db.models.Base import BaseModel


class RecommendationStatus(str, enum.Enum):
    OPEN = "open"
    DONE = "done"
    DISMISSED = "dismissed"


class RecommendationPriority(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class RecommendationTask(BaseModel):
    __tablename__ = "recommendation_tasks"
    __table_args__ = (
        UniqueConstraint(
            "project_id", "url_id", "source_fingerprint",
            name="uq_recommendation_tasks_source",
        ),
        # Supports the open-work queue listing.
        Index(
            "ix_recommendation_tasks_work_queue",
            "project_id",
            "status",
            "priority",
            "is_current",
        ),
    )

    project_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False, index=True,
    )
    url_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("urls.id", ondelete="CASCADE"),
        nullable=False, index=True,
    )
    evaluation_run_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("llm_page_evaluation_runs.id", ondelete="SET NULL"),
        nullable=True, index=True,
    )
    source_fingerprint: Mapped[str] = mapped_column(String(64), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    category: Mapped[str | None] = mapped_column(String(100), nullable=True)
    priority: Mapped[RecommendationPriority] = mapped_column(
        SqlEnum(
            RecommendationPriority, name="recommendation_priority_enum", native_enum=False,
            values_callable=lambda enum_cls: [member.value for member in enum_cls],
        ),
        nullable=False, default=RecommendationPriority.MEDIUM,
    )
    status: Mapped[RecommendationStatus] = mapped_column(
        SqlEnum(
            RecommendationStatus, name="recommendation_status_enum", native_enum=False,
            values_callable=lambda enum_cls: [member.value for member in enum_cls],
        ),
        nullable=False, default=RecommendationStatus.OPEN,
    )
    is_current: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    dismissed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    dismissal_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
