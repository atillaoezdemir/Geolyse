from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class FetchedPage:
    url: str
    html: str
    status_code: int