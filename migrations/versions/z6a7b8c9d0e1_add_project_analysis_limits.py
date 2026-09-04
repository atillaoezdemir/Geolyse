"""add project analysis limits

Revision ID: z6a7b8c9d0e1
Revises: y5z6a7b8c9d0
Create Date: 2026-09-03 00:00:00.000000
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "z6a7b8c9d0e1"
down_revision: Union[str, Sequence[str], None] = "y5z6a7b8c9d0"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "projects", sa.Column("worker_limit", sa.Integer(), nullable=False, server_default="20")
    )
    op.add_column(
        "projects", sa.Column("ai_limit", sa.Integer(), nullable=False, server_default="20")
    )
    op.alter_column("projects", "worker_limit", server_default=None)
    op.alter_column("projects", "ai_limit", server_default=None)


def downgrade() -> None:
    op.drop_column("projects", "ai_limit")
    op.drop_column("projects", "worker_limit")
