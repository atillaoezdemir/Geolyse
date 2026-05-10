from dataclasses import dataclass

from flows.classify_pages.models.page_type import PageType


@dataclass(frozen=True, slots=True)
class DomainClassificationSummary:
    domain: str
    requested_limit: int
    total_urls_from_db: int
    successfully_fetched: int
    failed_fetches: int
    counts_by_page_type: dict[PageType, int]
    ratios_by_page_type: dict[PageType, float]

    def print_summary(self) -> None:
        print("=================================================")
        print("DOMAIN CLASSIFICATION SUMMARY")
        print("=================================================")
        print(f"Domain: {self.domain}")
        print(f"Requested limit: {self.requested_limit}")
        print(f"URLs loaded from DB: {self.total_urls_from_db}")
        print(f"Successfully fetched: {self.successfully_fetched}")
        print(f"Failed fetches: {self.failed_fetches}")
        print("-------------------------------------------------")

        for page_type, count in sorted(
            self.counts_by_page_type.items(),
            key=lambda item: item[0].value,
        ):
            ratio = self.ratios_by_page_type.get(page_type, 0.0)
            print(f"{page_type.value}: {count} ({ratio:.2f}%)")

        print("=================================================")