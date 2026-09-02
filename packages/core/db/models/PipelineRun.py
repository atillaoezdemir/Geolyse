from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from decimal import Decimal
from typing import Any

from sqlalchemy import DateTime, Enum as SqlEnum, ForeignKey, Integer, JSON, Numeric, String
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from packages.core.db.models.Base import BaseModel
from packages.core.pipeline_runs import PipelineRunStatus

if TYPE_CHECKING:
    from packages.core.db.models.Project import Project
    from packages.core.db.models.PipelineRunStage import PipelineRunStage


class PipelineRun(BaseModel):
    __tablename__ = "pipeline_runs"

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

    project_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("projects.id", ondelete="CASCADE"),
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
