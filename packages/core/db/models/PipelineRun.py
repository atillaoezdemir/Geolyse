from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import DateTime, Enum as SqlEnum, ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from packages.core.db.models.Base import BaseModel
from packages.core.pipeline_runs import PipelineRunStatus

if TYPE_CHECKING:
    from packages.core.db.models.Project import Project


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
        ForeignKey("projects.id", ondelete="SET NULL"),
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

    project: Mapped[Project | None] = relationship(
        "Project",
    )
