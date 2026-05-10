from dataclasses import dataclass

from flows.classify_pages.models.classification_reason import ClassificationReason
from flows.classify_pages.models.page_type import PageType

# pydantic
@dataclass(frozen=True, slots=True)
class PageClassificationResult:
    url: str
    page_type: PageType
    confidence: float
    score: float
    reasons: list[ClassificationReason]
    scores_by_page_type: dict[PageType, float]
    reasons_by_page_type: dict[PageType, list[ClassificationReason]]