from prefect import task

from flows.classify_pages.models.fetched_page import FetchedPage
from flows.classify_pages.models.parsed_page import ParsedPage
from flows.classify_pages.parser.page_parser import PageParser


@task(name="parse-page")
def parse_page_task(fetched_page: FetchedPage) -> ParsedPage:
    parser = PageParser()

    return parser.parse(
        url=fetched_page.url,
        html=fetched_page.html,
    )