"""add reusable project evaluation usage tracking

Revision ID: b8c9d0e1f2a3
Revises: a7b8c9d0e1f2
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql


revision: str = "b8c9d0e1f2a3"
down_revision: Union[str, Sequence[str], None] = "a7b8c9d0e1f2"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "llm_page_evaluation_runs",
        sa.Column("evaluation_config_hash", sa.String(length=64), nullable=True),
    )
    op.add_column(
        "project_content_evaluation_runs",
        sa.Column("automatic_retry_count", sa.Integer(), nullable=False, server_default="0"),
    )
    op.alter_column("project_content_evaluation_runs", "automatic_retry_count", server_default=None)
    op.create_table(
        "pipeline_run_content_evaluations",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("pipeline_run_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("evaluation_run_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("reused", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("updated_by", postgresql.UUID(as_uuid=True), nullable=True),
        sa.ForeignKeyConstraint(["pipeline_run_id"], ["pipeline_runs.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(
            ["evaluation_run_id"], ["project_content_evaluation_runs.id"], ondelete="CASCADE"
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "pipeline_run_id", "evaluation_run_id", name="uq_pipeline_run_content_evaluation"
        ),
    )
    op.create_index(
        "ix_pipeline_run_content_evaluations_pipeline_run_id",
        "pipeline_run_content_evaluations",
        ["pipeline_run_id"],
    )
    op.create_index(
        "ix_pipeline_run_content_evaluations_evaluation_run_id",
        "pipeline_run_content_evaluations",
        ["evaluation_run_id"],
    )


def downgrade() -> None:
    op.drop_column("llm_page_evaluation_runs", "evaluation_config_hash")
    op.drop_index(
        "ix_pipeline_run_content_evaluations_evaluation_run_id",
        table_name="pipeline_run_content_evaluations",
    )
    op.drop_index(
        "ix_pipeline_run_content_evaluations_pipeline_run_id",
        table_name="pipeline_run_content_evaluations",
    )
    op.drop_table("pipeline_run_content_evaluations")
    op.drop_column("project_content_evaluation_runs", "automatic_retry_count")
