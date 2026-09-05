"""Create the Prefect PostgreSQL database without exposing credentials in logs."""

import logging
import os

import psycopg
from psycopg import sql


logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


def required_environment(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"Required environment variable {name} was not injected into the task.")
    return value


def main() -> None:
    host = required_environment("DB_HOST")
    port = int(required_environment("DB_PORT"))
    username = required_environment("DB_USERNAME")
    password = required_environment("DB_PASSWORD")
    app_database = required_environment("APP_DB_NAME")
    prefect_database = required_environment("PREFECT_DB_NAME")

    logger.info(
        "Connecting to PostgreSQL host=%s port=%s database=%s user=%s sslmode=require",
        host,
        port,
        app_database,
        username,
    )
    try:
        with psycopg.connect(
            host=host,
            port=port,
            dbname=app_database,
            user=username,
            password=password,
            sslmode="require",
            connect_timeout=10,
            autocommit=True,
        ) as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT current_database(), current_user")
                database_name, database_user = cursor.fetchone()
                if database_name != app_database:
                    raise RuntimeError(
                        f"Connected to unexpected database {database_name!r}; expected {app_database!r}."
                    )
                logger.info("Connected successfully as database user %s.", database_user)

                cursor.execute("SELECT 1 FROM pg_database WHERE datname = %s", (prefect_database,))
                if cursor.fetchone() is not None:
                    logger.info("Prefect database already exists; no changes were made.")
                    return

                cursor.execute(
                    sql.SQL("CREATE DATABASE {} OWNER {}").format(
                        sql.Identifier(prefect_database),
                        sql.Identifier(username),
                    )
                )
                logger.info("Prefect database was created successfully.")
    except psycopg.OperationalError:
        logger.exception(
            "PostgreSQL connection failed. Check RDS availability, subnet routing, security groups, "
            "secret injection, and TLS settings."
        )
        raise
    except psycopg.Error:
        logger.exception("PostgreSQL rejected the database initialization operation.")
        raise
    except Exception:
        logger.exception("Prefect database initialization failed before completion.")
        raise


if __name__ == "__main__":
    main()
