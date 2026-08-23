"""merge crawl config and content evaluation heads

Revision ID: j1e2f3a4b5c6
Revises: c4d5e6f7a8b9, i0d1e2f3a4b5
Create Date: 2026-08-23 00:00:00.000000
"""

from typing import Sequence, Union


revision: str = "j1e2f3a4b5c6"
down_revision: Union[str, Sequence[str], None] = (
    "c4d5e6f7a8b9",
    "i0d1e2f3a4b5",
)
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
