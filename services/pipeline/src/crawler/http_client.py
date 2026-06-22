from __future__ import annotations

from dataclasses import dataclass

import httpx


@dataclass(frozen=True)
class FetchedPage:
    original_url: str
    final_url: str
    status_code: int
    content: str
    content_type: str | None


class HTTPClient:
    def __init__(self, timeout_seconds: float = 15.0) -> None:
        self.timeout = httpx.Timeout(timeout_seconds)

    async def fetch(self, url: str) -> FetchedPage:
        async with httpx.AsyncClient(
            follow_redirects=True,
            timeout=self.timeout,
            headers={
                "User-Agent": "Project-Geolyse/1.0",
                "Accept": "text/html,application/xhtml+xml",
            },
        ) as client:
            response = await client.get(url)
            response.raise_for_status()

            return FetchedPage(
                original_url=url,
                final_url=str(response.url),
                status_code=response.status_code,
                content=response.text,
                content_type=response.headers.get("content-type"),
            )