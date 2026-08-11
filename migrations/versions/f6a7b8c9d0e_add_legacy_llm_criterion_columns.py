"""repair LLM criterion schema after the v2 rebuild

Revision ID: f6a7b8c9d0e
Revises: e5f6a7b8c9d0
Create Date: 2026-08-10 00:00:00.000000
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "f6a7b8c9d0e"
down_revision: Union[str, Sequence[str], None] = "e5f6a7b8c9d0"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    criterion_columns = {
        column["name"] for column in sa.inspect(op.get_bind()).get_columns("llm_criteria")
    }
    if "required_input_keys" not in criterion_columns:
        op.add_column(
            "llm_criteria",
            sa.Column(
                "required_input_keys",
                sa.JSON(),
                nullable=False,
                server_default=sa.text("'[]'::json"),
            ),
        )
    if "expected_output_schema" not in criterion_columns:
        op.add_column(
            "llm_criteria",
            sa.Column(
                "expected_output_schema",
                sa.JSON(),
                nullable=False,
                server_default=sa.text("'{}'::json"),
            ),
        )

    content_type_columns = {
        column["name"] for column in sa.inspect(op.get_bind()).get_columns("llm_content_types")
    }
    if "expected_output_schema" in content_type_columns:
        op.drop_column("llm_content_types", "expected_output_schema")
    if "required_input_keys" in content_type_columns:
        op.drop_column("llm_content_types", "required_input_keys")


def downgrade() -> None:
    op.add_column(
        "llm_content_types",
        sa.Column(
            "required_input_keys",
            sa.JSON(),
            nullable=False,
            server_default=sa.text("'[]'::json"),
        ),
    )
    op.add_column(
        "llm_content_types",
        sa.Column(
            "expected_output_schema",
            sa.JSON(),
            nullable=False,
            server_default=sa.text("'{}'::json"),
        ),
    )
    op.drop_column("llm_criteria", "expected_output_schema")
    op.drop_column("llm_criteria", "required_input_keys")
