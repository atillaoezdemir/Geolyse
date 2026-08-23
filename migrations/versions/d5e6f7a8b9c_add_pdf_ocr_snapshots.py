"""add OCR-completed PDF snapshot metadata

Revision ID: d5e6f7a8b9c
Revises: c4d5e6f7a8b
Create Date: 2026-08-22 00:00:00.000000
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "d5e6f7a8b9c"
down_revision: Union[str, Sequence[str], None] = "c4d5e6f7a8b"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "pdf_content_snapshots",
        sa.Column("pages_ocr_processed", sa.JSON(), nullable=False, server_default="[]"),
    )
    op.drop_constraint(
        "uq_pdf_content_snapshots_document_hash",
        "pdf_content_snapshots",
        type_="unique",
    )
    op.create_unique_constraint(
        "uq_pdf_content_snapshots_document_hash_extractor",
        "pdf_content_snapshots",
        ["pdf_document_id", "content_hash", "extractor_version"],
    )


def downgrade() -> None:
    op.drop_constraint(
        "uq_pdf_content_snapshots_document_hash_extractor",
        "pdf_content_snapshots",
        type_="unique",
    )
    op.create_unique_constraint(
        "uq_pdf_content_snapshots_document_hash",
        "pdf_content_snapshots",
        ["pdf_document_id", "content_hash"],
    )
    op.drop_column("pdf_content_snapshots", "pages_ocr_processed")
