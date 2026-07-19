"""sync legacy project and url schema

Revision ID: 9b1f3c7d4e55
Revises: 8f0d8e7b9c10
Create Date: 2026-06-23 18:00:00.000000
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "9b1f3c7d4e55"
down_revision: Union[str, Sequence[str], None] = "8f0d8e7b9c10"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        ALTER TABLE projects
        ADD COLUMN IF NOT EXISTS domain VARCHAR(255)
        """
    )
    op.execute(
        """
        ALTER TABLE projects
        ADD COLUMN IF NOT EXISTS base_url TEXT
        """
    )
    op.execute(
        """
        ALTER TABLE projects
        ADD COLUMN IF NOT EXISTS sitemap_url TEXT
        """
    )

    op.execute(
        """
        UPDATE projects
        SET website_url = COALESCE(NULLIF(website_url, ''), 'https://example.com')
        """
    )
    op.execute(
        """
        UPDATE projects
        SET domain = COALESCE(
            NULLIF(domain, ''),
            LOWER(
                REGEXP_REPLACE(
                    REGEXP_REPLACE(website_url, '^https?://', ''),
                    '/.*$',
                    ''
                )
            )
        )
        """
    )
    op.execute(
        """
        UPDATE projects
        SET base_url = COALESCE(
            NULLIF(base_url, ''),
            CASE
                WHEN website_url LIKE 'http%' THEN website_url
                ELSE 'https://' || domain
            END
        )
        """
    )
    op.execute(
        """
        UPDATE projects
        SET sitemap_url = COALESCE(sitemap_url, '')
        """
    )
    op.execute(
        """
        UPDATE projects
        SET keywords = COALESCE(keywords, '[]'::jsonb)
        """
    )
    op.execute(
        """
        UPDATE projects
        SET data_sources = COALESCE(data_sources, '[]'::jsonb)
        """
    )
    op.execute(
        """
        ALTER TABLE projects
        ALTER COLUMN domain SET NOT NULL
        """
    )
    op.execute(
        """
        ALTER TABLE projects
        ALTER COLUMN base_url SET NOT NULL
        """
    )
    op.execute(
        """
        ALTER TABLE projects
        ALTER COLUMN website_url SET NOT NULL
        """
    )
    op.execute(
        """
        ALTER TABLE projects
        ALTER COLUMN sitemap_url SET NOT NULL
        """
    )

    op.execute(
        """
        DO $$
        BEGIN
            IF EXISTS (
                SELECT 1
                FROM information_schema.columns
                WHERE table_name = 'projects'
                AND column_name = 'last_scan_at'
                AND data_type IN ('integer', 'bigint')
            ) THEN
                ALTER TABLE projects
                ALTER COLUMN last_scan_at TYPE TIMESTAMPTZ
                USING CASE
                    WHEN last_scan_at IS NULL THEN NULL
                    ELSE to_timestamp(last_scan_at)
                END;
            END IF;
        END$$;
        """
    )

    op.execute(
        """
        ALTER TABLE projects
        DROP COLUMN IF EXISTS email
        """
    )
    op.execute(
        """
        ALTER TABLE projects
        DROP COLUMN IF EXISTS password_hash
        """
    )
    op.execute(
        """
        ALTER TABLE projects
        DROP CONSTRAINT IF EXISTS projects_email_key
        """
    )
    op.execute(
        """
        ALTER TABLE projects
        DROP CONSTRAINT IF EXISTS uq_projects_domain
        """
    )
    op.execute(
        """
        ALTER TABLE projects
        ADD CONSTRAINT uq_projects_domain UNIQUE (domain)
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS ix_projects_domain
        ON projects (domain)
        """
    )

    op.execute(
        """
        ALTER TABLE urls
        ADD COLUMN IF NOT EXISTS project_id UUID
        """
    )
    op.execute(
        """
        ALTER TABLE urls
        ADD CONSTRAINT fk_urls_project_id_projects
        FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
        """
    )
    op.execute(
        """
        DROP INDEX IF EXISTS ix_urls_project_id
        """
    )
    op.execute(
        """
        CREATE INDEX IF NOT EXISTS ix_urls_project_id
        ON urls (project_id)
        """
    )
    op.execute(
        """
        ALTER TABLE urls
        DROP CONSTRAINT IF EXISTS urls_url_key
        """
    )
    op.execute(
        """
        ALTER TABLE urls
        DROP CONSTRAINT IF EXISTS uq_urls_project_id_url
        """
    )
    op.execute(
        """
        ALTER TABLE urls
        ADD CONSTRAINT uq_urls_project_id_url UNIQUE (project_id, url)
        """
    )


def downgrade() -> None:
    op.execute(
        """
        ALTER TABLE urls
        DROP CONSTRAINT IF EXISTS uq_urls_project_id_url
        """
    )
    op.execute(
        """
        ALTER TABLE urls
        DROP CONSTRAINT IF EXISTS fk_urls_project_id_projects
        """
    )
    op.execute(
        """
        DROP INDEX IF EXISTS ix_urls_project_id
        """
    )
    op.execute(
        """
        ALTER TABLE urls
        DROP COLUMN IF EXISTS project_id
        """
    )

    op.execute(
        """
        ALTER TABLE projects
        DROP CONSTRAINT IF EXISTS uq_projects_domain
        """
    )
    op.execute(
        """
        DROP INDEX IF EXISTS ix_projects_domain
        """
    )
    op.execute(
        """
        ALTER TABLE projects
        ADD COLUMN IF NOT EXISTS email VARCHAR(255)
        """
    )
    op.execute(
        """
        ALTER TABLE projects
        ADD COLUMN IF NOT EXISTS password_hash VARCHAR(255)
        """
    )
    op.execute(
        """
        ALTER TABLE projects
        DROP COLUMN IF EXISTS sitemap_url
        """
    )
    op.execute(
        """
        ALTER TABLE projects
        DROP COLUMN IF EXISTS base_url
        """
    )
    op.execute(
        """
        ALTER TABLE projects
        DROP COLUMN IF EXISTS domain
        """
    )
