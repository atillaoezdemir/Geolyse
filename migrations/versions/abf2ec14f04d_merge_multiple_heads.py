"""merge_multiple_heads

Revision ID: abf2ec14f04d
Revises: e5b7c9d1a3f4, e7b2c4d6f8a0, f8b9c0d1e2f3
Create Date: 2026-08-15 11:56:50.000000

"""
from typing import Sequence, Union

# revision identifiers, used by Alembic.
revision: str = "abf2ec14f04d"
down_revision: Union[str, Sequence[str], None] = (
    "e5b7c9d1a3f4",
    "e7b2c4d6f8a0",
    "f8b9c0d1e2f3",
)
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
