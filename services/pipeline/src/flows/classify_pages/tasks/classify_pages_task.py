from prefect import task

from flows.classify_pages.classifier.page_classifier import PageClassifier
from flows.classify_pages.models.page_classification_result import PageClassificationResult
from flows.classify_pages.models.parsed_page import ParsedPage


@task(name="classify-page")
def classify_page_task(parsed_page: ParsedPage) -> PageClassificationResult:
    classifier = PageClassifier()
    return classifier.classify(parsed_page)