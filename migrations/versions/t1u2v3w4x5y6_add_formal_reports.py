"""add immutable formal report artifacts

Revision ID: t1u2v3w4x5y6
Revises: s0t1u2v3w4x5
Create Date: 2026-09-02 00:00:00.000000
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import UUID


revision: str = "t1u2v3w4x5y6"
down_revision: Union[str, Sequence[str], None] = "s0t1u2v3w4x5"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "pipeline_runs",
        sa.Column("thinking_tokens", sa.Integer(), nullable=False, server_default="0"),
    )
    op.create_table(
        "formal_reports",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("project_id", UUID(as_uuid=True), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("source_pipeline_run_id", UUID(as_uuid=True), sa.ForeignKey("pipeline_runs.id", ondelete="RESTRICT"), nullable=False),
        sa.Column("generation_pipeline_run_id", UUID(as_uuid=True), sa.ForeignKey("pipeline_runs.id", ondelete="RESTRICT"), nullable=False, unique=True),
        sa.Column("language", sa.String(2), nullable=False),
        sa.Column("status", sa.String(32), nullable=False, server_default="queued"),
        sa.Column("document_number", sa.String(80), nullable=False, unique=True),
        sa.Column("archive_version", sa.Integer(), nullable=False),
        sa.Column("source_snapshot", sa.JSON(), nullable=False, server_default=sa.text("'{}'::json")),
        sa.Column("narrative", sa.JSON(), nullable=False, server_default=sa.text("'{}'::json")),
        sa.Column("file_name", sa.String(255), nullable=True),
        sa.Column("pdf_content", sa.LargeBinary(), nullable=True),
        sa.Column("pdf_sha256", sa.String(64), nullable=True),
        sa.Column("generated_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("provider", sa.String(100), nullable=True),
        sa.Column("model", sa.String(100), nullable=True),
        sa.Column("input_tokens", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("output_tokens", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("thinking_tokens", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("total_tokens", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("estimated_cost", sa.Numeric(14, 6), nullable=True),
        sa.Column("cost_currency", sa.String(3), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("created_by", UUID(as_uuid=True), nullable=True),
        sa.Column("updated_by", UUID(as_uuid=True), nullable=True),
    )
    op.create_index("ix_formal_reports_project_id", "formal_reports", ["project_id"])
    op.create_index("ix_formal_reports_source_pipeline_run_id", "formal_reports", ["source_pipeline_run_id"])
    op.create_index("ix_formal_reports_status", "formal_reports", ["status"])


def downgrade() -> None:
    op.drop_table("formal_reports")
    op.drop_column("pipeline_runs", "thinking_tokens")
