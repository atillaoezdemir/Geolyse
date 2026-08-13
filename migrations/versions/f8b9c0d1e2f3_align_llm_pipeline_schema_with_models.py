"""align LLM pipeline schema with models

Revision ID: f8b9c0d1e2f3
Revises: f6a7b8c9d0e
Create Date: 2026-08-11 00:00:00.000000
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "f8b9c0d1e2f3"
down_revision: Union[str, Sequence[str], None] = "f6a7b8c9d0e"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "llm_step_results",
        sa.Column(
            "payload",
            sa.JSON(),
            nullable=False,
            server_default=sa.text("'{}'::json"),
        ),
    )
    op.alter_column("llm_step_results", "payload", server_default=None)
    op.add_column("llm_step_results", sa.Column("structured_output", sa.JSON(), nullable=True))

    op.add_column(
        "llm_step_runs",
        sa.Column(
            "mode",
            sa.String(length=9),
            nullable=False,
            server_default="aggregate",
        ),
    )
    op.alter_column("llm_step_runs", "mode", server_default=None)
    op.add_column(
        "llm_step_runs",
        sa.Column(
            "resolved_context",
            sa.JSON(),
            nullable=False,
            server_default=sa.text("'{}'::json"),
        ),
    )
    op.alter_column("llm_step_runs", "resolved_context", server_default=None)

    op.alter_column("llm_criteria", "name", existing_type=sa.String(length=255), nullable=True)
    _make_step_run_fields_nullable(nullable=True)
    op.alter_column("llm_step_results", "raw_response", existing_type=sa.Text(), nullable=True)
    op.alter_column(
        "llm_step_results",
        "parse_status",
        existing_type=sa.String(length=32),
        nullable=True,
    )


def downgrade() -> None:
    op.alter_column(
        "llm_step_results",
        "parse_status",
        existing_type=sa.String(length=32),
        nullable=False,
    )
    op.alter_column("llm_step_results", "raw_response", existing_type=sa.Text(), nullable=False)
    _make_step_run_fields_nullable(nullable=False)
    op.alter_column("llm_criteria", "name", existing_type=sa.String(length=255), nullable=False)

    op.drop_column("llm_step_runs", "resolved_context")
    op.drop_column("llm_step_runs", "mode")

    op.drop_column("llm_step_results", "structured_output")
    op.drop_column("llm_step_results", "payload")


def _make_step_run_fields_nullable(*, nullable: bool) -> None:
    columns = (
        ("page_evaluation_run_id", sa.UUID()),
        ("url_id", sa.UUID()),
        ("step_id", sa.UUID()),
        ("model", sa.String(length=100)),
        ("page_url", sa.String(length=2048)),
        ("step_code", sa.String(length=100)),
        ("prompt_template", sa.Text()),
        ("rendered_prompt", sa.Text()),
    )
    for column_name, column_type in columns:
        op.alter_column(
            "llm_step_runs",
            column_name,
            existing_type=column_type,
            nullable=nullable,
        )
