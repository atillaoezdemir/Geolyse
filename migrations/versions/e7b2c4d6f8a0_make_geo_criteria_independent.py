"""make GEO criteria independent

Revision ID: e7b2c4d6f8a0
Revises: d3a4b5c6d7e8
Create Date: 2026-08-11 00:00:00.000000
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op


revision: str = "e7b2c4d6f8a0"
down_revision: Union[str, Sequence[str], None] = "d3a4b5c6d7e8"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column(
        "llm_criteria",
        "weight",
        existing_type=sa.Float(),
        nullable=True,
    )
    op.execute("UPDATE llm_criteria SET weight = NULL")


def downgrade() -> None:
    op.execute("UPDATE llm_criteria SET weight = 1.0 WHERE weight IS NULL")
    op.alter_column(
        "llm_criteria",
        "weight",
        existing_type=sa.Float(),
        nullable=False,
    )
