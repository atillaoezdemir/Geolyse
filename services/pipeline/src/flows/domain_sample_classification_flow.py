from collections import Counter

from prefect import flow

from flows.classify_pages.models.domain_classification_summary import DomainClassificationSummary
from flows.classify_pages.models.page_classification_result import PageClassificationResult
from flows.classify_pages.models.page_type import PageType
from flows.classify_pages.tasks.classify_pages_task import classify_page_task
from flows.classify_pages.tasks.fetch_pages_task import fetch_page_task
from flows.classify_pages.tasks.load_domain_urls_task import load_domain_urls_task
from flows.classify_pages.tasks.parse_pages_task import parse_page_task


@flow(name="domain-sample-classification-flow")
def domain_sample_classification_flow(
    domain: str,
    limit: int,
) -> DomainClassificationSummary:
    urls = load_domain_urls_task(
        domain=domain,
        limit=limit,
    )

    results: list[PageClassificationResult] = []
    failed_fetches = 0

    for url in urls:
        fetched_page = fetch_page_task(url)

        if fetched_page is None:
            failed_fetches += 1
            continue

        parsed_page = parse_page_task(fetched_page)
        classification_result = classify_page_task(parsed_page)

        results.append(classification_result)

        top_scores = sorted(
            classification_result.scores_by_page_type.items(),
            key=lambda item: item[1],
            reverse=True,
        )[:3]

        top_score_text = ", ".join(
            f"{page_type.value}={score:.2f}"
            for page_type, score in top_scores
        )

        print(
            f"{classification_result.page_type.value.upper()} "
            f"{classification_result.confidence:.2f} "
            f"{classification_result.url} "
            f"top_scores=[{top_score_text}] "
            f"reasons={[reason.value for reason in classification_result.reasons]}"
        )

    counts = Counter(result.page_type for result in results)

    counts_by_page_type: dict[PageType, int] = {
        page_type: counts.get(page_type, 0)
        for page_type in PageType
    }

    successfully_fetched = len(results)

    ratios_by_page_type: dict[PageType, float] = {}

    for page_type, count in counts_by_page_type.items():
        if successfully_fetched == 0:
            ratios_by_page_type[page_type] = 0.0
        else:
            ratios_by_page_type[page_type] = round(
                count / successfully_fetched * 100,
                2,
            )

    summary = DomainClassificationSummary(
        domain=domain,
        requested_limit=limit,
        total_urls_from_db=len(urls),
        successfully_fetched=successfully_fetched,
        failed_fetches=failed_fetches,
        counts_by_page_type=counts_by_page_type,
        ratios_by_page_type=ratios_by_page_type,
    )

    summary.print_summary()

    return summary