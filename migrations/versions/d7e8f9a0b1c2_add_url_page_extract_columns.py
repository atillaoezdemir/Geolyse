"""add url page extract columns

Revision ID: d7e8f9a0b1c2
Revises: c1f2a3b4c5d6
Create Date: 2026-06-22 22:45:00.000000
"""

from typing import Sequence, Union

from alembic import op


revision: str = "d7e8f9a0b1c2"
down_revision: Union[str, Sequence[str], None] = "2e55a971cec4"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        ALTER TABLE urls
        ADD COLUMN IF NOT EXISTS h1 TEXT
        """
    )

    op.execute(
        """
        ALTER TABLE urls
        ADD COLUMN IF NOT EXISTS first_500_words TEXT
        """
    )


def downgrade() -> None:
    op.execute(
        """
        ALTER TABLE urls
        DROP COLUMN IF EXISTS first_500_words
        """
    )

    op.execute(
        """
        ALTER TABLE urls
        DROP COLUMN IF EXISTS h1
        """
    )