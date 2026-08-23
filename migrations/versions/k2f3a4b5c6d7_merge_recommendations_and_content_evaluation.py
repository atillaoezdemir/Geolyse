"""merge recommendation tasks and content evaluation heads

Revision ID: k2f3a4b5c6d7
Revises: d5e6f7a8b9c0, j1e2f3a4b5c6
"""

from __future__ import annotations

from collections.abc import Sequence


revision: str = "k2f3a4b5c6d7"
down_revision: str | Sequence[str] | None = (
    "d5e6f7a8b9c0",
    "j1e2f3a4b5c6",
)
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
