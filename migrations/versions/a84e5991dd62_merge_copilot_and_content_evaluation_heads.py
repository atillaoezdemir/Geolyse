"""merge_copilot_and_content_evaluation_heads

Revision ID: a84e5991dd62
Revises: b1c2d3e4f5a6, b8c9d0e1f2a3
Create Date: 2026-09-06 21:33:00.000000

"""
from typing import Sequence, Union

# revision identifiers, used by Alembic.
revision: str = "a84e5991dd62"
down_revision: Union[str, Sequence[str], None] = ("b1c2d3e4f5a6", "b8c9d0e1f2a3")
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
