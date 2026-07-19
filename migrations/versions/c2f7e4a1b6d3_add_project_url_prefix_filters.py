"""add project url prefix filters

Revision ID: c2f7e4a1b6d3
Revises: b8c4e2f6d1a9
Create Date: 2026-06-24 13:30:00.000000
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "c2f7e4a1b6d3"
down_revision: Union[str, Sequence[str], None] = "b8c4e2f6d1a9"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "projects",
        sa.Column("include_url_prefixes", sa.JSON(), nullable=True),
    )
    op.add_column(
        "projects",
        sa.Column("exclude_url_prefixes", sa.JSON(), nullable=True),
    )
    op.execute(
        """
        UPDATE projects
        SET include_url_prefixes = '[]'::json,
            exclude_url_prefixes = '[]'::json
        WHERE include_url_prefixes IS NULL
           OR exclude_url_prefixes IS NULL
        """
    )
    op.alter_column("projects", "include_url_prefixes", nullable=False)
    op.alter_column("projects", "exclude_url_prefixes", nullable=False)


def downgrade() -> None:
    op.drop_column("projects", "exclude_url_prefixes")
    op.drop_column("projects", "include_url_prefixes")
