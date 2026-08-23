"""add page-level PDF snapshot content

Revision ID: e6f7a8b9c0d1
Revises: d5e6f7a8b9c
Create Date: 2026-08-22 00:00:00.000000
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "e6f7a8b9c0d1"
down_revision: Union[str, Sequence[str], None] = "d5e6f7a8b9c"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "pdf_content_snapshot_pages",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.UUID(), nullable=True),
        sa.Column("updated_by", sa.UUID(), nullable=True),
        sa.Column("pdf_content_snapshot_id", sa.UUID(), nullable=False),
        sa.Column("page_number", sa.Integer(), nullable=False),
        sa.Column("source", sa.Text(), nullable=False),
        sa.Column("raw_markdown", sa.Text(), nullable=True),
        sa.Column("normalized_markdown", sa.Text(), nullable=True),
        sa.Column("text_content", sa.Text(), nullable=True),
        sa.Column("ocr_confidence", sa.Float(), nullable=True),
        sa.Column("has_table", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("has_columns", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("normalization_warnings", sa.JSON(), nullable=False, server_default="[]"),
        sa.ForeignKeyConstraint(["pdf_content_snapshot_id"], ["pdf_content_snapshots.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "pdf_content_snapshot_id",
            "page_number",
            name="uq_pdf_content_snapshot_pages_snapshot_page",
        ),
    )
    op.create_index(
        "ix_pdf_content_snapshot_pages_pdf_content_snapshot_id",
        "pdf_content_snapshot_pages",
        ["pdf_content_snapshot_id"],
    )


def downgrade() -> None:
    op.drop_index("ix_pdf_content_snapshot_pages_pdf_content_snapshot_id", table_name="pdf_content_snapshot_pages")
    op.drop_table("pdf_content_snapshot_pages")
