"""add pipeline runs table

Revision ID: f1a2b3c4d5e6
Revises: c2f7e4a1b6d3, e4f5a6b7c8d9
Create Date: 2026-07-19 00:00:00.000000
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "f1a2b3c4d5e6"
down_revision: Union[str, Sequence[str], None] = (
    "c2f7e4a1b6d3",
    "e4f5a6b7c8d9",
)
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "pipeline_runs",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("pipeline_name", sa.String(length=128), nullable=False),
        sa.Column(
            "status",
            sa.Enum(
                "QUEUED",
                "RUNNING",
                "SUCCEEDED",
                "FAILED",
                "CANCELLED",
                name="pipeline_run_status_enum",
                native_enum=False,
            ),
            nullable=False,
        ),
        sa.Column("prefect_flow_run_id", sa.String(length=64), nullable=True),
        sa.Column("project_id", sa.UUID(), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("error_type", sa.String(length=100), nullable=True),
        sa.Column("error_message", sa.String(length=500), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.UUID(), nullable=True),
        sa.Column("updated_by", sa.UUID(), nullable=True),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_pipeline_runs_pipeline_name", "pipeline_runs", ["pipeline_name"])
    op.create_index(
        "ix_pipeline_runs_prefect_flow_run_id",
        "pipeline_runs",
        ["prefect_flow_run_id"],
    )
    op.create_index("ix_pipeline_runs_project_id", "pipeline_runs", ["project_id"])


def downgrade() -> None:
    op.drop_index("ix_pipeline_runs_project_id", table_name="pipeline_runs")
    op.drop_index("ix_pipeline_runs_prefect_flow_run_id", table_name="pipeline_runs")
    op.drop_index("ix_pipeline_runs_pipeline_name", table_name="pipeline_runs")
    op.drop_table("pipeline_runs")
