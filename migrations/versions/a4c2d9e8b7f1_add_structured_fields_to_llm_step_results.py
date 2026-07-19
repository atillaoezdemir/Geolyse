"""add structured fields to llm step results

Revision ID: a4c2d9e8b7f1
Revises: 9b1f3c7d4e55
Create Date: 2026-06-24 11:00:00.000000
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "a4c2d9e8b7f1"
down_revision: Union[str, Sequence[str], None] = "9b1f3c7d4e55"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("llm_step_results", sa.Column("score", sa.Float(), nullable=True))
    op.add_column("llm_step_results", sa.Column("structured_output", sa.JSON(), nullable=True))


def downgrade() -> None:
    op.drop_column("llm_step_results", "structured_output")
    op.drop_column("llm_step_results", "score")
