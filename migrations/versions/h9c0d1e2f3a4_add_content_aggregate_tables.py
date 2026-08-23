"""add page and project content evaluation storage

Revision ID: h9c0d1e2f3a4
Revises: g8b9c0d1e2f3
Create Date: 2026-08-23 00:00:00.000000
"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = "h9c0d1e2f3a4"
down_revision: Union[str, Sequence[str], None] = "g8b9c0d1e2f3"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def _base() -> list[sa.Column]:
    return [sa.Column("id", sa.UUID(), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), nullable=False), sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False), sa.Column("created_by", sa.UUID(), nullable=True), sa.Column("updated_by", sa.UUID(), nullable=True)]

def _result_columns() -> list[sa.Column]:
    return [sa.Column("status", sa.String(32), nullable=False), sa.Column("provider", sa.String(100), nullable=False), sa.Column("model", sa.String(100), nullable=False), sa.Column("prompt_template", sa.Text(), nullable=False), sa.Column("rendered_prompt", sa.Text(), nullable=True), sa.Column("raw_response", sa.Text(), nullable=True), sa.Column("result_payload", sa.JSON(), nullable=False, server_default="{}"), sa.Column("final_score", sa.Float(), nullable=True), sa.Column("summary", sa.Text(), nullable=True), sa.Column("gaps", sa.JSON(), nullable=False, server_default="[]"), sa.Column("recommendations", sa.JSON(), nullable=False, server_default="[]"), sa.Column("error_message", sa.Text(), nullable=True), sa.Column("started_at", sa.DateTime(timezone=True), nullable=False), sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True), sa.Column("input_tokens", sa.Integer(), nullable=False, server_default="0"), sa.Column("output_tokens", sa.Integer(), nullable=False, server_default="0"), sa.Column("total_tokens", sa.Integer(), nullable=False, server_default="0"), sa.Column("estimated_cost", sa.Numeric(14, 6), nullable=True), sa.Column("cost_currency", sa.String(3), nullable=True)]

def upgrade() -> None:
    op.create_table("page_content_evaluation_runs", *_base(), sa.Column("project_id", sa.UUID(), nullable=False), sa.Column("url_id", sa.UUID(), nullable=False), sa.Column("pipeline_run_id", sa.UUID(), nullable=True), sa.Column("html_evaluation_run_id", sa.UUID(), nullable=True), sa.Column("pdf_evaluation_run_ids", sa.JSON(), nullable=False, server_default="[]"), sa.Column("input_hash", sa.String(64), nullable=False), *_result_columns(), sa.ForeignKeyConstraint(["project_id"],["projects.id"],ondelete="CASCADE"), sa.ForeignKeyConstraint(["url_id"],["urls.id"],ondelete="CASCADE"), sa.ForeignKeyConstraint(["pipeline_run_id"],["pipeline_runs.id"],ondelete="SET NULL"), sa.ForeignKeyConstraint(["html_evaluation_run_id"],["llm_page_evaluation_runs.id"],ondelete="SET NULL"), sa.PrimaryKeyConstraint("id"), sa.UniqueConstraint("url_id","html_evaluation_run_id","input_hash",name="uq_page_content_evaluation_inputs"))
    op.create_table("project_content_evaluation_runs", *_base(), sa.Column("project_id", sa.UUID(), nullable=False), sa.Column("pipeline_run_id", sa.UUID(), nullable=True), sa.Column("page_evaluation_run_ids", sa.JSON(), nullable=False, server_default="[]"), *_result_columns(), sa.ForeignKeyConstraint(["project_id"],["projects.id"],ondelete="CASCADE"), sa.ForeignKeyConstraint(["pipeline_run_id"],["pipeline_runs.id"],ondelete="SET NULL"), sa.PrimaryKeyConstraint("id"))

def downgrade() -> None:
    op.drop_table("project_content_evaluation_runs")
    op.drop_table("page_content_evaluation_runs")
