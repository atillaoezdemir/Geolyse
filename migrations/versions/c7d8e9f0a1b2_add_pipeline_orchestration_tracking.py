"""add pipeline orchestration tracking

Revision ID: c7d8e9f0a1b2
Revises: abf2ec14f04d
Create Date: 2026-08-22 00:00:00.000000
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "c7d8e9f0a1b2"
down_revision: Union[str, Sequence[str], None] = "abf2ec14f04d"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("pipeline_runs", sa.Column("current_stage", sa.String(64), nullable=True))
    op.add_column(
        "pipeline_runs",
        sa.Column("config_snapshot", sa.JSON(), nullable=False, server_default=sa.text("'{}'")),
    )
    op.add_column(
        "pipeline_runs",
        sa.Column("result_summary", sa.JSON(), nullable=False, server_default=sa.text("'{}'")),
    )
    for column_name in (
        "urls_discovered",
        "urls_processed",
        "pdfs_discovered",
        "pdfs_parsed",
        "pages_sent_to_llm",
        "error_count",
        "input_tokens",
        "output_tokens",
        "total_tokens",
    ):
        op.add_column(
            "pipeline_runs",
            sa.Column(column_name, sa.Integer(), nullable=False, server_default="0"),
        )
    op.add_column("pipeline_runs", sa.Column("provider", sa.String(100), nullable=True))
    op.add_column("pipeline_runs", sa.Column("model", sa.String(100), nullable=True))
    op.add_column("pipeline_runs", sa.Column("estimated_cost", sa.Numeric(14, 6), nullable=True))
    op.add_column("pipeline_runs", sa.Column("cost_currency", sa.String(3), nullable=True))

    op.create_table(
        "pipeline_run_stages",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("pipeline_run_id", sa.UUID(), nullable=False),
        sa.Column("stage_name", sa.String(64), nullable=False),
        sa.Column(
            "status",
            sa.Enum(
                "QUEUED",
                "RUNNING",
                "SUCCEEDED",
                "FAILED",
                "SKIPPED",
                name="pipeline_run_stage_status_enum",
                native_enum=False,
            ),
            nullable=False,
        ),
        sa.Column("attempt", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("prefect_flow_run_id", sa.String(64), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("metrics", sa.JSON(), nullable=False, server_default=sa.text("'{}'")),
        sa.Column("error_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("failure_reason", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.UUID(), nullable=True),
        sa.Column("updated_by", sa.UUID(), nullable=True),
        sa.ForeignKeyConstraint(["pipeline_run_id"], ["pipeline_runs.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_pipeline_run_stages_pipeline_run_id", "pipeline_run_stages", ["pipeline_run_id"]
    )
    op.create_index("ix_pipeline_run_stages_stage_name", "pipeline_run_stages", ["stage_name"])

    op.add_column(
        "llm_page_evaluation_runs", sa.Column("pipeline_run_id", sa.UUID(), nullable=True)
    )
    op.create_foreign_key(
        "llm_page_evaluation_runs_pipeline_run_id_fkey",
        "llm_page_evaluation_runs",
        "pipeline_runs",
        ["pipeline_run_id"],
        ["id"],
        ondelete="SET NULL",
    )
    op.create_index(
        "ix_llm_page_evaluation_runs_pipeline_run_id",
        "llm_page_evaluation_runs",
        ["pipeline_run_id"],
    )

    op.add_column("llm_step_runs", sa.Column("pipeline_run_id", sa.UUID(), nullable=True))
    op.create_foreign_key(
        "llm_step_runs_pipeline_run_id_fkey",
        "llm_step_runs",
        "pipeline_runs",
        ["pipeline_run_id"],
        ["id"],
        ondelete="SET NULL",
    )
    op.create_index("ix_llm_step_runs_pipeline_run_id", "llm_step_runs", ["pipeline_run_id"])
    for column_name in ("input_tokens", "output_tokens", "total_tokens"):
        op.add_column(
            "llm_step_runs",
            sa.Column(column_name, sa.Integer(), nullable=False, server_default="0"),
        )
    op.add_column("llm_step_runs", sa.Column("estimated_cost", sa.Numeric(14, 6), nullable=True))
    op.add_column("llm_step_runs", sa.Column("cost_currency", sa.String(3), nullable=True))


def downgrade() -> None:
    op.drop_column("llm_step_runs", "cost_currency")
    op.drop_column("llm_step_runs", "estimated_cost")
    for column_name in ("total_tokens", "output_tokens", "input_tokens"):
        op.drop_column("llm_step_runs", column_name)
    op.drop_index("ix_llm_step_runs_pipeline_run_id", table_name="llm_step_runs")
    op.drop_constraint("llm_step_runs_pipeline_run_id_fkey", "llm_step_runs", type_="foreignkey")
    op.drop_column("llm_step_runs", "pipeline_run_id")

    op.drop_index(
        "ix_llm_page_evaluation_runs_pipeline_run_id", table_name="llm_page_evaluation_runs"
    )
    op.drop_constraint(
        "llm_page_evaluation_runs_pipeline_run_id_fkey",
        "llm_page_evaluation_runs",
        type_="foreignkey",
    )
    op.drop_column("llm_page_evaluation_runs", "pipeline_run_id")

    op.drop_index("ix_pipeline_run_stages_stage_name", table_name="pipeline_run_stages")
    op.drop_index("ix_pipeline_run_stages_pipeline_run_id", table_name="pipeline_run_stages")
    op.drop_table("pipeline_run_stages")

    for column_name in (
        "cost_currency",
        "estimated_cost",
        "model",
        "provider",
        "total_tokens",
        "output_tokens",
        "input_tokens",
        "error_count",
        "pages_sent_to_llm",
        "pdfs_parsed",
        "pdfs_discovered",
        "urls_processed",
        "urls_discovered",
        "result_summary",
        "config_snapshot",
        "current_stage",
    ):
        op.drop_column("pipeline_runs", column_name)
