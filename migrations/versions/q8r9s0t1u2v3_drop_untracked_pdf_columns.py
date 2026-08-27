"""drop the untracked pdf_documents columns

Revision ID: q8r9s0t1u2v3
Revises: p7q8r9s0t1u2
Create Date: 2026-08-27 00:00:00.000000
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op


revision: str = "q8r9s0t1u2v3"
down_revision: Union[str, Sequence[str], None] = "p7q8r9s0t1u2"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


# These columns exist only on databases where someone added them by hand: no model, no migration
# and no branch describes them, and nothing reads or writes them. They are dropped conditionally
# because a database built from this migration history never had them in the first place.
UNTRACKED_COLUMNS = (
    "last_http_status",
    "last_access_result",
    "last_final_url",
    "last_content_type",
)


def upgrade() -> None:
    for column in UNTRACKED_COLUMNS:
        op.execute(sa.text(f'ALTER TABLE pdf_documents DROP COLUMN IF EXISTS "{column}"'))


def downgrade() -> None:
    # Recreating the columns would only reintroduce the drift, and the data they held cannot be
    # restored by a migration that never created it.
    pass
