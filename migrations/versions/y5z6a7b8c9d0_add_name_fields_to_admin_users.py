"""add name fields to admin users

Revision ID: y5z6a7b8c9d0
Revises: w4x5y6z7a8b9
Create Date: 2026-09-03 00:00:00.000000
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "y5z6a7b8c9d0"
down_revision: Union[str, Sequence[str], None] = "w4x5y6z7a8b9"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("admin_users", sa.Column("first_name", sa.String(length=100), nullable=True))
    op.add_column("admin_users", sa.Column("last_name", sa.String(length=100), nullable=True))


def downgrade() -> None:
    op.drop_column("admin_users", "last_name")
    op.drop_column("admin_users", "first_name")
