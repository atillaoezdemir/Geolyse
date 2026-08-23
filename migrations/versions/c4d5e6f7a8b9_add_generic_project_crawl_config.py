"""add generic project crawl configuration

Revision ID: c4d5e6f7a8b9
Revises: c7d8e9f0a1b2
Create Date: 2026-08-22 13:00:00.000000
"""

from __future__ import annotations

from typing import Sequence, Union
from urllib.parse import urlparse

import sqlalchemy as sa
from alembic import op


revision: str = "c4d5e6f7a8b9"
down_revision: Union[str, Sequence[str], None] = "c7d8e9f0a1b2"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _legacy_prefix(value: str) -> tuple[str | None, str]:
    candidate = value.strip()
    parsed = urlparse(candidate)
    host = parsed.hostname.lower() if parsed.hostname else None
    path = parsed.path if parsed.scheme and parsed.hostname else candidate
    if not path.startswith("/"):
        path = f"/{path}"
    return host, path.rstrip("/") or "/"


def upgrade() -> None:
    op.add_column("projects", sa.Column("allowed_hosts", sa.JSON(), nullable=True))
    op.add_column("projects", sa.Column("include_path_prefixes", sa.JSON(), nullable=True))
    op.add_column("projects", sa.Column("exclude_path_prefixes", sa.JSON(), nullable=True))
    op.add_column("projects", sa.Column("max_urls", sa.Integer(), nullable=False, server_default="200"))
    op.add_column("projects", sa.Column("max_depth", sa.Integer(), nullable=False, server_default="4"))
    op.add_column("projects", sa.Column("max_pdfs", sa.Integer(), nullable=False, server_default="10"))
    op.add_column(
        "projects", sa.Column("max_pdfs_per_page", sa.Integer(), nullable=False, server_default="3")
    )
    op.add_column(
        "projects", sa.Column("respect_robots_txt", sa.Boolean(), nullable=False, server_default=sa.true())
    )
    op.add_column(
        "projects", sa.Column("request_timeout", sa.Integer(), nullable=False, server_default="10")
    )
    op.add_column("projects", sa.Column("retry_count", sa.Integer(), nullable=False, server_default="2"))
    op.add_column(
        "projects", sa.Column("concurrency_limit", sa.Integer(), nullable=False, server_default="5")
    )

    connection = op.get_bind()
    project_table = sa.table(
        "projects",
        sa.column("id"),
        sa.column("allowed_hosts", sa.JSON()),
        sa.column("include_path_prefixes", sa.JSON()),
        sa.column("exclude_path_prefixes", sa.JSON()),
    )
    projects = list(
        connection.execute(
            sa.text(
                "SELECT id, domain, include_url_prefixes, exclude_url_prefixes FROM projects"
            )
        ).mappings()
    )
    for project in projects:
        hosts = {str(project["domain"]).lower()}
        includes: list[str] = []
        excludes: list[str] = []
        for raw_prefix in project["include_url_prefixes"] or []:
            host, path = _legacy_prefix(str(raw_prefix))
            if host:
                hosts.add(host)
            if path not in includes:
                includes.append(path)
        for raw_prefix in project["exclude_url_prefixes"] or []:
            _, path = _legacy_prefix(str(raw_prefix))
            if path not in excludes:
                excludes.append(path)

        connection.execute(
            project_table.update()
            .where(project_table.c.id == project["id"])
            .values(
                allowed_hosts=sorted(hosts),
                include_path_prefixes=includes or ["/"],
                exclude_path_prefixes=excludes,
            )
        )

    op.alter_column("projects", "allowed_hosts", nullable=False)
    op.alter_column("projects", "include_path_prefixes", nullable=False)
    op.alter_column("projects", "exclude_path_prefixes", nullable=False)
    op.drop_column("projects", "include_url_prefixes")
    op.drop_column("projects", "exclude_url_prefixes")


def downgrade() -> None:
    op.add_column("projects", sa.Column("include_url_prefixes", sa.JSON(), nullable=True))
    op.add_column("projects", sa.Column("exclude_url_prefixes", sa.JSON(), nullable=True))
    connection = op.get_bind()
    connection.execute(
        sa.text(
            "UPDATE projects SET include_url_prefixes=include_path_prefixes, "
            "exclude_url_prefixes=exclude_path_prefixes"
        )
    )
    op.alter_column("projects", "include_url_prefixes", nullable=False)
    op.alter_column("projects", "exclude_url_prefixes", nullable=False)

    for column_name in (
        "concurrency_limit",
        "retry_count",
        "request_timeout",
        "respect_robots_txt",
        "max_pdfs_per_page",
        "max_pdfs",
        "max_depth",
        "max_urls",
        "exclude_path_prefixes",
        "include_path_prefixes",
        "allowed_hosts",
    ):
        op.drop_column("projects", column_name)
