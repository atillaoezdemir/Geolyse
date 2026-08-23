"""add project aggregate input hash

Revision ID: i0d1e2f3a4b5
Revises: h9c0d1e2f3a4
Create Date: 2026-08-23 00:00:00.000000
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "i0d1e2f3a4b5"
down_revision: Union[str, Sequence[str], None] = "h9c0d1e2f3a4"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_index(
        "ix_page_content_evaluation_runs_project_id",
        "page_content_evaluation_runs",
        ["project_id"],
    )
    op.create_index(
        "ix_page_content_evaluation_runs_url_id",
        "page_content_evaluation_runs",
        ["url_id"],
    )
    op.create_index(
        "ix_page_content_evaluation_runs_pipeline_run_id",
        "page_content_evaluation_runs",
        ["pipeline_run_id"],
    )
    op.create_index(
        "ix_page_content_evaluation_runs_html_evaluation_run_id",
        "page_content_evaluation_runs",
        ["html_evaluation_run_id"],
    )
    op.create_index(
        "ix_project_content_evaluation_runs_project_id",
        "project_content_evaluation_runs",
        ["project_id"],
    )
    op.create_index(
        "ix_project_content_evaluation_runs_pipeline_run_id",
        "project_content_evaluation_runs",
        ["pipeline_run_id"],
    )
    op.add_column(
        "project_content_evaluation_runs",
        sa.Column("input_hash", sa.String(length=64), nullable=True),
    )
    op.execute(
        "UPDATE project_content_evaluation_runs "
        "SET input_hash = md5(id::text) WHERE input_hash IS NULL"
    )
    op.alter_column("project_content_evaluation_runs", "input_hash", nullable=False)
    op.create_unique_constraint(
        "uq_project_content_evaluation_inputs",
        "project_content_evaluation_runs",
        ["project_id", "input_hash"],
    )


def downgrade() -> None:
    op.drop_constraint(
        "uq_project_content_evaluation_inputs",
        "project_content_evaluation_runs",
        type_="unique",
    )
    op.drop_column("project_content_evaluation_runs", "input_hash")
    op.drop_index(
        "ix_project_content_evaluation_runs_pipeline_run_id",
        table_name="project_content_evaluation_runs",
    )
    op.drop_index(
        "ix_project_content_evaluation_runs_project_id",
        table_name="project_content_evaluation_runs",
    )
    op.drop_index(
        "ix_page_content_evaluation_runs_html_evaluation_run_id",
        table_name="page_content_evaluation_runs",
    )
    op.drop_index(
        "ix_page_content_evaluation_runs_pipeline_run_id",
        table_name="page_content_evaluation_runs",
    )
    op.drop_index(
        "ix_page_content_evaluation_runs_url_id",
        table_name="page_content_evaluation_runs",
    )
    op.drop_index(
        "ix_page_content_evaluation_runs_project_id",
        table_name="page_content_evaluation_runs",
    )
