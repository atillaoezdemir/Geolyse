from sqlalchemy import engine_from_config
from sqlalchemy import pool
import sqlalchemy as sa
from alembic import context

import os

from packages.core.db.models.Base import Base
import packages.core.db.models  # noqa: F401

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

DATABASE_URL = os.getenv("DATABASE_URL")

config = context.config

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL must be set before running Alembic migrations.")

config.set_main_option("sqlalchemy.url", DATABASE_URL)


target_metadata = Base.metadata


def compare_non_native_enum_type(
    context,
    inspected_column,
    metadata_column,
    inspected_type,
    metadata_type,
) -> bool | None:
    """Treat a non-native Enum and its VARCHAR column as the same type.

    Models declare statuses as `Enum(..., native_enum=False)`, which PostgreSQL stores as a plain
    VARCHAR. Reflection only ever sees that VARCHAR, so without this every status column would be
    reported as drift forever. The column still has to be a string wide enough for the longest
    member; anything else is real drift. Returning None leaves other comparisons to Alembic.
    """
    if isinstance(metadata_type, sa.Enum) and not metadata_type.native_enum:
        if not isinstance(inspected_type, sa.String):
            return True
        if inspected_type.length is None or metadata_type.length is None:
            return False
        return inspected_type.length < metadata_type.length
    return None


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        compare_type=compare_non_native_enum_type,
        version_table="app_alembic_version",
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=compare_non_native_enum_type,
            version_table="app_alembic_version",
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
