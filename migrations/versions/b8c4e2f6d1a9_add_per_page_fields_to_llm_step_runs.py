"""add per-page fields to llm step runs

Revision ID: b8c4e2f6d1a9
Revises: a4c2d9e8b7f1
Create Date: 2026-06-24 12:00:00.000000
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "b8c4e2f6d1a9"
down_revision: Union[str, Sequence[str], None] = "a4c2d9e8b7f1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "llm_step_runs",
        sa.Column("mode", sa.String(length=32), nullable=True),
    )
    op.add_column(
        "llm_step_runs",
        sa.Column("parent_step_run_id", sa.UUID(), nullable=True),
    )
    op.add_column(
        "llm_step_runs",
        sa.Column("page_url", sa.String(length=2048), nullable=True),
    )

    op.execute(
        """
        UPDATE llm_step_runs
        SET mode = 'aggregate'
        WHERE mode IS NULL
        """
    )
    op.alter_column("llm_step_runs", "mode", nullable=False)

    op.create_foreign_key(
        "fk_llm_step_runs_parent_step_run_id",
        "llm_step_runs",
        "llm_step_runs",
        ["parent_step_run_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.create_index(
        "ix_llm_step_runs_parent_step_run_id",
        "llm_step_runs",
        ["parent_step_run_id"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_llm_step_runs_parent_step_run_id", table_name="llm_step_runs")
    op.drop_constraint("fk_llm_step_runs_parent_step_run_id", "llm_step_runs", type_="foreignkey")
    op.drop_column("llm_step_runs", "page_url")
    op.drop_column("llm_step_runs", "parent_step_run_id")
    op.drop_column("llm_step_runs", "mode")
