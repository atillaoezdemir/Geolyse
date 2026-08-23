from __future__ import annotations

from dataclasses import dataclass

import httpx


@dataclass(frozen=True)
class FetchedPage:
    original_url: str
    final_url: str
    status_code: int
    content: str
    raw_content: bytes
    content_type: str | None
    etag: str | None
    last_modified: str | None


class HTTPClient:
    def __init__(self, timeout_seconds: float = 15.0, max_html_bytes: int = 10 * 1024 * 1024) -> None:
        self.timeout = httpx.Timeout(timeout_seconds)
        self.max_html_bytes = max_html_bytes

    async def fetch(self, url: str) -> FetchedPage:
        async with httpx.AsyncClient(
            follow_redirects=True,
            timeout=self.timeout,
            headers={
                "User-Agent": "Project-Geolyse/1.0",
                "Accept": "text/html,application/xhtml+xml",
            },
        ) as client, client.stream("GET", url) as response:
            response.raise_for_status()
            content_type = response.headers.get("content-type")
            if not _is_html_content_type(content_type):
                raise ValueError(f"Expected HTML content but received {content_type or 'no content type'}")

            declared_length = response.headers.get("content-length")
            if declared_length and int(declared_length) > self.max_html_bytes:
                raise ValueError(f"HTML exceeds size limit of {self.max_html_bytes} bytes")

            chunks: list[bytes] = []
            content_length = 0
            async for chunk in response.aiter_bytes():
                content_length += len(chunk)
                if content_length > self.max_html_bytes:
                    raise ValueError(f"HTML exceeds size limit of {self.max_html_bytes} bytes")
                chunks.append(chunk)
            raw_content = b"".join(chunks)
            encoding = response.encoding or "utf-8"
            content = raw_content.decode(encoding, errors="replace")

            return FetchedPage(
                original_url=url,
                final_url=str(response.url),
                status_code=response.status_code,
                content=content,
                raw_content=raw_content,
                content_type=content_type,
                etag=response.headers.get("etag"),
                last_modified=response.headers.get("last-modified"),
            )


def _is_html_content_type(content_type: str | None) -> bool:
    if not content_type:
        return False
    normalized = content_type.lower()
    return "text/html" in normalized or "application/xhtml+xml" in normalized
