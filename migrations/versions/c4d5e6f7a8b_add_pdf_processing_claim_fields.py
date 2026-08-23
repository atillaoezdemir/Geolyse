"""add PDF processing claim fields

Revision ID: c4d5e6f7a8b
Revises: b2c3d4e5f6a7
Create Date: 2026-08-22 00:00:00.000000
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "c4d5e6f7a8b"
down_revision: Union[str, Sequence[str], None] = "b2c3d4e5f6a7"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("pdf_documents", sa.Column("processing_started_at", sa.DateTime(timezone=True)))
    op.add_column("pdf_documents", sa.Column("next_retry_at", sa.DateTime(timezone=True)))
    op.create_index(
        "ix_pdf_documents_project_status_processing",
        "pdf_documents",
        ["project_id", "status", "processing_started_at"],
    )


def downgrade() -> None:
    op.drop_index("ix_pdf_documents_project_status_processing", table_name="pdf_documents")
    op.drop_column("pdf_documents", "next_retry_at")
    op.drop_column("pdf_documents", "processing_started_at")
