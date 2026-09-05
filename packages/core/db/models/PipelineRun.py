from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from decimal import Decimal
from typing import Any

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Enum as SqlEnum,
    ForeignKey,
    Index,
    Integer,
    JSON,
    Numeric,
    String,
    text,
)
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from packages.core.db.models.Base import BaseModel
from packages.core.pipeline_runs import (
    CompletionNotificationStatus,
    PipelineRunCancellationReason,
    PipelineRunStatus,
)

if TYPE_CHECKING:
    from packages.core.db.models.Project import Project
    from packages.core.db.models.PipelineRunStage import PipelineRunStage


class PipelineRun(BaseModel):
    __tablename__ = "pipeline_runs"
    __table_args__ = (
        CheckConstraint("attempt_number >= 1", name="ck_pipeline_runs_attempt_number"),
        CheckConstraint(
            "submission_attempts >= 0",
            name="ck_pipeline_runs_submission_attempts",
        ),
        Index(
            "uq_pipeline_runs_active_project_pipeline",
            "project_id",
            "pipeline_name",
            unique=True,
            postgresql_where=text(
                "status IN ('PENDING_SUBMISSION', 'QUEUED', 'RUNNING', 'CANCELLING')"
            ),
            sqlite_where=text(
                "status IN ('PENDING_SUBMISSION', 'QUEUED', 'RUNNING', 'CANCELLING')"
            ),
        ),
        Index(
            "uq_pipeline_runs_request_idempotency",
            "project_id",
            "pipeline_name",
            "idempotency_key",
            unique=True,
            postgresql_where=text("idempotency_key IS NOT NULL"),
            sqlite_where=text("idempotency_key IS NOT NULL"),
        ),
        Index(
            "uq_pipeline_runs_prefect_flow_run_id",
            "prefect_flow_run_id",
            unique=True,
            postgresql_where=text("prefect_flow_run_id IS NOT NULL"),
            sqlite_where=text("prefect_flow_run_id IS NOT NULL"),
        ),
        Index(
            "uq_pipeline_runs_retry_of",
            "retry_of_run_id",
            unique=True,
            postgresql_where=text("retry_of_run_id IS NOT NULL"),
            sqlite_where=text("retry_of_run_id IS NOT NULL"),
        ),
        Index("ix_pipeline_runs_submission_due", "status", "next_submission_at"),
        Index("ix_pipeline_runs_heartbeat", "status", "heartbeat_at"),
        Index("ix_pipeline_runs_reconcile_due", "status", "reconcile_lease_until"),
    )

    def __init__(self, **kwargs: Any) -> None:
        run_id = kwargs.setdefault("id", uuid4())
        kwargs.setdefault("root_run_id", run_id)
        super().__init__(**kwargs)

    pipeline_name: Mapped[str] = mapped_column(
        String(128),
        nullable=False,
        index=True,
    )

    status: Mapped[PipelineRunStatus] = mapped_column(
        SqlEnum(
            PipelineRunStatus,
            name="pipeline_run_status_enum",
            native_enum=False,
            length=32,
            values_callable=lambda enum_cls: [member.value for member in enum_cls],
        ),
        nullable=False,
        default=PipelineRunStatus.QUEUED,
    )

    prefect_flow_run_id: Mapped[str | None] = mapped_column(
        String(64),
        nullable=True,
        index=True,
    )

    idempotency_key: Mapped[str | None] = mapped_column(String(128), nullable=True)

    submission_attempts: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    next_submission_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    submission_lease_until: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    root_run_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("pipeline_runs.id", ondelete="CASCADE"),
        nullable=False,
    )
    retry_of_run_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("pipeline_runs.id", ondelete="SET NULL"),
        nullable=True,
    )
    attempt_number: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    heartbeat_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_prefect_state: Mapped[str | None] = mapped_column(String(32), nullable=True)
    last_prefect_state_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    last_reconciled_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    reconcile_failures: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    stale_observations: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    reconcile_lease_until: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    cancellation_requested_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    cancellation_reason: Mapped[PipelineRunCancellationReason | None] = mapped_column(
        SqlEnum(
            PipelineRunCancellationReason,
            name="pipeline_run_cancellation_reason_enum",
            native_enum=False,
            length=32,
            values_callable=lambda enum_cls: [member.value for member in enum_cls],
        ),
        nullable=True,
    )
    failure_code: Mapped[str | None] = mapped_column(String(64), nullable=True)
    retryable: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    retry_not_before: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    project_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )

    triggered_by_user_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("admin_users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    completion_notification_status: Mapped[CompletionNotificationStatus] = mapped_column(
        SqlEnum(
            CompletionNotificationStatus,
            name="completion_notification_status_enum",
            native_enum=False,
            length=32,
            values_callable=lambda enum_cls: [member.value for member in enum_cls],
        ),
        nullable=False,
        default=CompletionNotificationStatus.NOT_REQUESTED,
    )
    completion_notification_attempts: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )
    completion_notification_lease_until: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    completion_notification_sent_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    completion_notification_last_error: Mapped[str | None] = mapped_column(String(500), nullable=True)

    error_type: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    error_message: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    current_stage: Mapped[str | None] = mapped_column(String(64), nullable=True)
    config_snapshot: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    result_summary: Mapped[dict[str, Any]] = mapped_column(JSON, nullable=False, default=dict)
    urls_discovered: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    urls_processed: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    pdfs_discovered: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    pdfs_parsed: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    pages_sent_to_llm: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    error_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    provider: Mapped[str | None] = mapped_column(String(100), nullable=True)
    model: Mapped[str | None] = mapped_column(String(100), nullable=True)
    input_tokens: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    output_tokens: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    thinking_tokens: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    total_tokens: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    estimated_cost: Mapped[Decimal | None] = mapped_column(Numeric(14, 6), nullable=True)
    cost_currency: Mapped[str | None] = mapped_column(String(3), nullable=True)

    project: Mapped[Project | None] = relationship(
        "Project",
    )

    stages: Mapped[list[PipelineRunStage]] = relationship(
        "PipelineRunStage",
        back_populates="pipeline_run",
        cascade="all, delete-orphan",
        order_by="PipelineRunStage.created_at",
    )
