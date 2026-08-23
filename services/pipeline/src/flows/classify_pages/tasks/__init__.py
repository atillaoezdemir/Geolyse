from flows.classify_pages.tasks.classify_pages_task import classify_page_task
from flows.classify_pages.tasks.fetch_pages_task import fetch_page_task
from flows.classify_pages.tasks.load_domain_urls_task import load_domain_urls_task
from flows.classify_pages.tasks.load_domain_snapshots_task import load_domain_snapshots_task
from flows.classify_pages.tasks.parse_pages_task import parse_page_task

__all__ = [
    "classify_page_task",
    "fetch_page_task",
    "load_domain_urls_task",
    "load_domain_snapshots_task",
    "parse_page_task",
]
