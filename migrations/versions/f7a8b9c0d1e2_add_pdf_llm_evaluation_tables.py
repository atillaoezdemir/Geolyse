"""add PDF LLM chunks and evaluation runs

Revision ID: f7a8b9c0d1e2
Revises: e6f7a8b9c0d1
Create Date: 2026-08-23 00:00:00.000000
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "f7a8b9c0d1e2"
down_revision: Union[str, Sequence[str], None] = "e6f7a8b9c0d1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _base_columns() -> list[sa.Column]:
    return [
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.UUID(), nullable=True),
        sa.Column("updated_by", sa.UUID(), nullable=True),
    ]


def upgrade() -> None:
    op.create_table(
        "pdf_llm_chunks",
        *_base_columns(),
        sa.Column("pdf_content_snapshot_id", sa.UUID(), nullable=False),
        sa.Column("sequence_number", sa.Integer(), nullable=False),
        sa.Column("page_start", sa.Integer(), nullable=False),
        sa.Column("page_end", sa.Integer(), nullable=False),
        sa.Column("markdown_content", sa.Text(), nullable=False),
        sa.Column("content_hash", sa.String(length=64), nullable=False),
        sa.Column("estimated_input_tokens", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("extraction_notes", sa.JSON(), nullable=False, server_default="[]"),
        sa.ForeignKeyConstraint(["pdf_content_snapshot_id"], ["pdf_content_snapshots.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("pdf_content_snapshot_id", "content_hash", name="uq_pdf_llm_chunks_snapshot_hash"),
    )
    op.create_index("ix_pdf_llm_chunks_pdf_content_snapshot_id", "pdf_llm_chunks", ["pdf_content_snapshot_id"])

    op.create_table(
        "pdf_llm_evaluation_runs",
        *_base_columns(),
        sa.Column("project_id", sa.UUID(), nullable=False),
        sa.Column("pdf_document_id", sa.UUID(), nullable=False),
        sa.Column("pdf_content_snapshot_id", sa.UUID(), nullable=False),
        sa.Column("pipeline_run_id", sa.UUID(), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("provider", sa.String(length=100), nullable=False),
        sa.Column("model", sa.String(length=100), nullable=False),
        sa.Column("chunk_prompt_template", sa.Text(), nullable=False),
        sa.Column("aggregation_prompt_template", sa.Text(), nullable=False),
        sa.Column("aggregation_rendered_prompt", sa.Text(), nullable=True),
        sa.Column("aggregation_raw_response", sa.Text(), nullable=True),
        sa.Column("final_score", sa.Integer(), nullable=True),
        sa.Column("executive_summary", sa.Text(), nullable=True),
        sa.Column("gaps", sa.JSON(), nullable=False, server_default="[]"),
        sa.Column("recommendations", sa.JSON(), nullable=False, server_default="[]"),
        sa.Column("result_payload", sa.JSON(), nullable=False, server_default="{}"),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("input_tokens", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("output_tokens", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("total_tokens", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("estimated_cost", sa.Numeric(precision=14, scale=6), nullable=True),
        sa.Column("cost_currency", sa.String(length=3), nullable=True),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["pdf_document_id"], ["pdf_documents.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["pdf_content_snapshot_id"], ["pdf_content_snapshots.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["pipeline_run_id"], ["pipeline_runs.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    for column in ("project_id", "pdf_document_id", "pdf_content_snapshot_id", "pipeline_run_id"):
        op.create_index(f"ix_pdf_llm_evaluation_runs_{column}", "pdf_llm_evaluation_runs", [column])

    op.create_table(
        "pdf_llm_chunk_runs",
        *_base_columns(),
        sa.Column("pdf_llm_evaluation_run_id", sa.UUID(), nullable=False),
        sa.Column("pdf_llm_chunk_id", sa.UUID(), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("prompt_template", sa.Text(), nullable=False),
        sa.Column("rendered_prompt", sa.Text(), nullable=False),
        sa.Column("raw_response", sa.Text(), nullable=True),
        sa.Column("parsed_output", sa.JSON(), nullable=False, server_default="{}"),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("retry_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("input_tokens", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("output_tokens", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("total_tokens", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("estimated_cost", sa.Numeric(precision=14, scale=6), nullable=True),
        sa.Column("cost_currency", sa.String(length=3), nullable=True),
        sa.ForeignKeyConstraint(["pdf_llm_evaluation_run_id"], ["pdf_llm_evaluation_runs.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["pdf_llm_chunk_id"], ["pdf_llm_chunks.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("pdf_llm_evaluation_run_id", "pdf_llm_chunk_id", name="uq_pdf_llm_chunk_runs_run_chunk"),
    )
    op.create_index("ix_pdf_llm_chunk_runs_pdf_llm_evaluation_run_id", "pdf_llm_chunk_runs", ["pdf_llm_evaluation_run_id"])
    op.create_index("ix_pdf_llm_chunk_runs_pdf_llm_chunk_id", "pdf_llm_chunk_runs", ["pdf_llm_chunk_id"])


def downgrade() -> None:
    op.drop_index("ix_pdf_llm_chunk_runs_pdf_llm_chunk_id", table_name="pdf_llm_chunk_runs")
    op.drop_index("ix_pdf_llm_chunk_runs_pdf_llm_evaluation_run_id", table_name="pdf_llm_chunk_runs")
    op.drop_table("pdf_llm_chunk_runs")
    for column in ("pipeline_run_id", "pdf_content_snapshot_id", "pdf_document_id", "project_id"):
        op.drop_index(f"ix_pdf_llm_evaluation_runs_{column}", table_name="pdf_llm_evaluation_runs")
    op.drop_table("pdf_llm_evaluation_runs")
    op.drop_index("ix_pdf_llm_chunks_pdf_content_snapshot_id", table_name="pdf_llm_chunks")
    op.drop_table("pdf_llm_chunks")
