import requests
from prefect import task

from flows.classify_pages.models.fetched_page import FetchedPage


@task(name="fetch-page")
def fetch_page_task(url: str, timeout_seconds: int = 15) -> FetchedPage | None:
    try:
        response = requests.get(
            url,
            timeout=timeout_seconds,
            headers={
                "User-Agent": "GeolyseBot/0.1 (+https://example.com/bot)",
            },
        )
    except requests.RequestException:
        return None

    content_type = response.headers.get("content-type", "").lower()

    if "text/html" not in content_type:
        return None

    return FetchedPage(
        url=url,
        html=response.text,
        status_code=response.status_code,
    )