from __future__ import annotations

from uuid import UUID

from sqlalchemy import Boolean, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from packages.core.db.models.Base import BaseModel


class PipelineRunContentEvaluation(BaseModel):
    """Records that a pipeline used a cached or newly-created project evaluation."""

    __tablename__ = "pipeline_run_content_evaluations"
    __table_args__ = (
        UniqueConstraint(
            "pipeline_run_id",
            "evaluation_run_id",
            name="uq_pipeline_run_content_evaluation",
        ),
    )

    pipeline_run_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("pipeline_runs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    evaluation_run_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("project_content_evaluation_runs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    reused: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
