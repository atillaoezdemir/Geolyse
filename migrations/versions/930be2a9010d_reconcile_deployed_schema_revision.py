"""reconcile deployed schema revision

Revision ID: 930be2a9010d
Revises: a84e5991dd62
Create Date: 2026-09-07 14:45:00.000000

"""
from typing import Sequence, Union


revision: str = "930be2a9010d"
down_revision: Union[str, Sequence[str], None] = "a84e5991dd62"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """The deployed database already records this revision."""


def downgrade() -> None:
    """No schema changes are associated with this recovery revision."""
