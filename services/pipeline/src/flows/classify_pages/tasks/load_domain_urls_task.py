from __future__ import annotations

import os

from prefect import task
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine


def create_database_engine() -> Engine:
    database_url = os.getenv("DATABASE_URL")

    if database_url is None or not database_url.strip():
        raise RuntimeError("Missing required environment variable: DATABASE_URL")

    return create_engine(database_url)


@task(name="load-domain-urls")
def load_domain_urls_task(
    domain: str,
    limit: int = 100,
) -> list[str]:
    engine = create_database_engine()

    normalized_domain = domain.removeprefix("https://").removeprefix("http://")
    normalized_domain = normalized_domain.removeprefix("www.")

    query = text(
        """
        SELECT url
        FROM urls
        WHERE url LIKE :https_www
           OR url LIKE :http_www
           OR url LIKE :https_root
           OR url LIKE :http_root
        ORDER BY id
        LIMIT :limit
        """
    )

    params: dict[str, str | int] = {
        "https_www": f"https://www.{normalized_domain}%",
        "http_www": f"http://www.{normalized_domain}%",
        "https_root": f"https://{normalized_domain}%",
        "http_root": f"http://{normalized_domain}%",
        "limit": limit,
    }

    with engine.connect() as connection:
        rows = connection.execute(query, params).fetchall()

    return [str(row.url) for row in rows]