"""add PDF LLM aggregate resume fields

Revision ID: g8b9c0d1e2f3
Revises: f7a8b9c0d1e2
Create Date: 2026-08-23 00:00:00.000000
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "g8b9c0d1e2f3"
down_revision: Union[str, Sequence[str], None] = "f7a8b9c0d1e2"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "pdf_llm_evaluation_runs",
        sa.Column("aggregation_status", sa.String(length=32), nullable=False, server_default="pending"),
    )
    op.add_column(
        "pdf_llm_evaluation_runs",
        sa.Column("aggregation_retry_count", sa.Integer(), nullable=False, server_default="0"),
    )
    op.add_column("pdf_llm_evaluation_runs", sa.Column("aggregation_error_message", sa.Text(), nullable=True))
    op.add_column(
        "pdf_llm_evaluation_runs",
        sa.Column("aggregation_input_tokens", sa.Integer(), nullable=False, server_default="0"),
    )
    op.add_column(
        "pdf_llm_evaluation_runs",
        sa.Column("aggregation_output_tokens", sa.Integer(), nullable=False, server_default="0"),
    )
    op.add_column(
        "pdf_llm_evaluation_runs",
        sa.Column("aggregation_total_tokens", sa.Integer(), nullable=False, server_default="0"),
    )
    op.add_column(
        "pdf_llm_evaluation_runs",
        sa.Column("aggregation_estimated_cost", sa.Numeric(precision=14, scale=6), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("pdf_llm_evaluation_runs", "aggregation_estimated_cost")
    op.drop_column("pdf_llm_evaluation_runs", "aggregation_total_tokens")
    op.drop_column("pdf_llm_evaluation_runs", "aggregation_output_tokens")
    op.drop_column("pdf_llm_evaluation_runs", "aggregation_input_tokens")
    op.drop_column("pdf_llm_evaluation_runs", "aggregation_error_message")
    op.drop_column("pdf_llm_evaluation_runs", "aggregation_retry_count")
    op.drop_column("pdf_llm_evaluation_runs", "aggregation_status")
