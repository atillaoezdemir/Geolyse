import re
from urllib.parse import urlparse
from flows.classify_pages.models.classification_reason import ClassificationReason
from flows.classify_pages.models.page_classification_result import PageClassificationResult
from flows.classify_pages.models.page_type import PageType
from flows.classify_pages.models.parsed_page import ParsedPage

from flows.classify_pages.classifier.heuristics import (
    ABOUT_URL_HINTS,
    AUTH_URL_HINTS,
    BLOG_URL_HINTS,
    CAREER_URL_HINTS,
    CHECKOUT_URL_HINTS,
    CONTACT_URL_HINTS,
    DOCUMENT_URL_HINTS,
    EVENT_URL_HINTS,
    FAQ_URL_HINTS,
    GUIDE_URL_HINTS,
    LEGAL_URL_HINTS,
    LISTING_URL_HINTS,
    LOCATION_URL_HINTS,
    NEWS_URL_HINTS,
    PRODUCT_URL_HINTS,
    PROGRAM_URL_HINTS,
    PROFILE_URL_HINTS,
    SEARCH_URL_HINTS,
    SERVICE_URL_HINTS,
    TECHNICAL_URL_HINTS,
)


class PageClassifier:
    UNKNOWN_THRESHOLD: float = 0.45
    AMBIGUITY_MARGIN: float = 0.08
    STRONG_CONFIDENCE_THRESHOLD: float = 0.75

    _URL_DATE_PATTERN: re.Pattern[str] = re.compile(
        r"/(20\d{2})/"
        r"|/(20\d{2})-\d{2}-\d{2}/"
        r"|/\d{4}/\d{2}/"
    )

    _DOCUMENT_FILE_EXTENSIONS: tuple[str, ...] = (
        ".pdf",
        ".doc",
        ".docx",
        ".xls",
        ".xlsx",
        ".ppt",
        ".pptx",
        ".odt",
        ".ods",
        ".odp",
    )

    _TECHNICAL_FILE_EXTENSIONS: tuple[str, ...] = (
        ".css",
        ".js",
        ".json",
        ".xml",
        ".rss",
        ".png",
        ".jpg",
        ".jpeg",
        ".gif",
        ".svg",
        ".webp",
        ".ico",
        ".woff",
        ".woff2",
        ".ttf",
    )

    _HIGH_PRIORITY_TYPES: tuple[PageType, ...] = (
        PageType.TECHNICAL,
        PageType.AUTH,
        PageType.CHECKOUT,
        PageType.SEARCH,
        PageType.LEGAL,
        PageType.CONTACT,
    )

    def classify(self, page: ParsedPage) -> PageClassificationResult:
        path = self._normalized_url_path(page.url)

        scores = self._empty_scores()
        reasons = self._empty_reasons()

        self._apply_file_extension_rules(path, scores, reasons)
        self._apply_url_rules(path, scores, reasons)
        self._apply_schema_rules(page, scores, reasons)
        self._apply_article_structure_rules(page, path, scores, reasons)
        self._apply_content_term_rules(page, scores, reasons)
        self._apply_quality_rules(page, scores, reasons)
        self._apply_conflict_rules(scores, reasons)

        scores = {
            page_type: self._clamp(score)
            for page_type, score in scores.items()
        }

        page_type = self._resolve_page_type(scores)
        best_known_type = self._best_known_page_type(scores)

        if page_type == PageType.UNKNOWN:
            confidence = scores[best_known_type]
            selected_reasons = reasons[best_known_type]
        else:
            confidence = scores[page_type]
            selected_reasons = reasons[page_type]

        return PageClassificationResult(
            url=page.url,
            page_type=page_type,
            confidence=confidence,
            score=confidence,
            reasons=selected_reasons,
            scores_by_page_type=scores,
            reasons_by_page_type=reasons,
        )

    def _apply_url_rules(
        self,
        path: str,
        scores: dict[PageType, float],
        reasons: dict[PageType, list[ClassificationReason]],
    ) -> None:
        if path in ("", "/"):
            self._add(
                scores,
                reasons,
                PageType.HOMEPAGE,
                0.95,
                ClassificationReason.URL_HOMEPAGE_HINT,
            )

        if self._contains_any(path, TECHNICAL_URL_HINTS):
            self._add(
                scores,
                reasons,
                PageType.TECHNICAL,
                0.90,
                ClassificationReason.URL_TECHNICAL_HINT,
            )

        if self._contains_any(path, AUTH_URL_HINTS):
            self._add(
                scores,
                reasons,
                PageType.AUTH,
                0.90,
                ClassificationReason.URL_AUTH_HINT,
            )

        if self._contains_any(path, CHECKOUT_URL_HINTS):
            self._add(
                scores,
                reasons,
                PageType.CHECKOUT,
                0.90,
                ClassificationReason.URL_CHECKOUT_HINT,
            )

        if self._contains_any(path, SEARCH_URL_HINTS):
            self._add(
                scores,
                reasons,
                PageType.SEARCH,
                0.85,
                ClassificationReason.URL_SEARCH_HINT,
            )

        if self._contains_any(path, LEGAL_URL_HINTS):
            self._add(
                scores,
                reasons,
                PageType.LEGAL,
                0.90,
                ClassificationReason.URL_LEGAL_HINT,
            )

        if self._contains_any(path, CONTACT_URL_HINTS):
            self._add(
                scores,
                reasons,
                PageType.CONTACT,
                0.80,
                ClassificationReason.URL_CONTACT_HINT,
            )

        if self._contains_any(path, FAQ_URL_HINTS):
            self._add(
                scores,
                reasons,
                PageType.FAQ,
                0.75,
                ClassificationReason.URL_FAQ_HINT,
            )

        if self._contains_any(path, ABOUT_URL_HINTS):
            self._add(
                scores,
                reasons,
                PageType.ABOUT,
                0.65,
                ClassificationReason.URL_ABOUT_HINT,
            )

        if self._contains_any(path, LISTING_URL_HINTS):
            self._add(
                scores,
                reasons,
                PageType.LISTING,
                0.60,
                ClassificationReason.URL_LISTING_HINT,
            )

        if self._contains_any(path, DOCUMENT_URL_HINTS):
            self._add(
                scores,
                reasons,
                PageType.DOCUMENT,
                0.65,
                ClassificationReason.URL_DOCUMENT_HINT,
            )

        if self._contains_any(path, NEWS_URL_HINTS):
            self._add(
                scores,
                reasons,
                PageType.NEWS,
                0.58,
                ClassificationReason.URL_NEWS_HINT,
            )

        if self._contains_any(path, BLOG_URL_HINTS):
            self._add(
                scores,
                reasons,
                PageType.BLOG,
                0.52,
                ClassificationReason.URL_BLOG_HINT,
            )

        if self._contains_any(path, GUIDE_URL_HINTS):
            self._add(
                scores,
                reasons,
                PageType.GUIDE,
                0.50,
                ClassificationReason.URL_GUIDE_HINT,
            )

        if self._contains_any(path, EVENT_URL_HINTS):
            self._add(
                scores,
                reasons,
                PageType.EVENT,
                0.58,
                ClassificationReason.URL_EVENT_HINT,
            )

        if self._contains_any(path, PROGRAM_URL_HINTS):
            self._add(
                scores,
                reasons,
                PageType.PROGRAM,
                0.56,
                ClassificationReason.URL_PROGRAM_HINT,
            )

        if self._contains_any(path, PRODUCT_URL_HINTS):
            self._add(
                scores,
                reasons,
                PageType.PRODUCT,
                0.55,
                ClassificationReason.URL_PRODUCT_HINT,
            )

        if self._contains_any(path, SERVICE_URL_HINTS):
            self._add(
                scores,
                reasons,
                PageType.SERVICE,
                0.52,
                ClassificationReason.URL_SERVICE_HINT,
            )

        if self._contains_any(path, LOCATION_URL_HINTS):
            self._add(
                scores,
                reasons,
                PageType.LOCATION,
                0.52,
                ClassificationReason.URL_LOCATION_HINT,
            )

        if self._contains_any(path, PROFILE_URL_HINTS):
            self._add(
                scores,
                reasons,
                PageType.PROFILE,
                0.48,
                ClassificationReason.URL_PROFILE_HINT,
            )

        if self._contains_any(path, CAREER_URL_HINTS):
            self._add(
                scores,
                reasons,
                PageType.CAREER,
                0.48,
                ClassificationReason.URL_CAREER_HINT,
            )

    def _apply_file_extension_rules(
        self,
        path: str,
        scores: dict[PageType, float],
        reasons: dict[PageType, list[ClassificationReason]],
    ) -> None:
        if path.endswith(self._DOCUMENT_FILE_EXTENSIONS):
            self._add(
                scores,
                reasons,
                PageType.DOCUMENT,
                0.95,
                ClassificationReason.URL_DOCUMENT_HINT,
            )

        if path.endswith(self._TECHNICAL_FILE_EXTENSIONS):
            self._add(
                scores,
                reasons,
                PageType.TECHNICAL,
                0.98,
                ClassificationReason.TECHNICAL_FILE_EXTENSION,
            )

    def _apply_schema_rules(
        self,
        page: ParsedPage,
        scores: dict[PageType, float],
        reasons: dict[PageType, list[ClassificationReason]],
    ) -> None:
        jsonld_types_lower = {item.lower() for item in page.jsonld_types}

        if "blogposting" in jsonld_types_lower:
            self._add(
                scores,
                reasons,
                PageType.BLOG,
                0.78,
                ClassificationReason.HAS_JSONLD_BLOGPOSTING,
            )

        if "newsarticle" in jsonld_types_lower:
            self._add(
                scores,
                reasons,
                PageType.NEWS,
                0.80,
                ClassificationReason.HAS_JSONLD_NEWSARTICLE,
            )

        if "article" in jsonld_types_lower:
            self._add(
                scores,
                reasons,
                PageType.BLOG,
                0.38,
                ClassificationReason.HAS_JSONLD_ARTICLE,
            )
            self._add(
                scores,
                reasons,
                PageType.NEWS,
                0.30,
                ClassificationReason.HAS_JSONLD_ARTICLE,
            )
            self._add(
                scores,
                reasons,
                PageType.GUIDE,
                0.18,
                ClassificationReason.HAS_JSONLD_ARTICLE,
            )

        if page.has_jsonld_article_fields:
            self._add(
                scores,
                reasons,
                PageType.BLOG,
                0.22,
                ClassificationReason.HAS_JSONLD_ARTICLE_FIELDS,
            )
            self._add(
                scores,
                reasons,
                PageType.NEWS,
                0.20,
                ClassificationReason.HAS_JSONLD_ARTICLE_FIELDS,
            )

        if page.has_faq_schema:
            self._add(
                scores,
                reasons,
                PageType.FAQ,
                0.90,
                ClassificationReason.HAS_FAQ_SCHEMA,
            )

        if page.has_event_schema:
            self._add(
                scores,
                reasons,
                PageType.EVENT,
                0.90,
                ClassificationReason.HAS_EVENT_SCHEMA,
            )

        if page.has_person_schema:
            self._add(
                scores,
                reasons,
                PageType.PROFILE,
                0.82,
                ClassificationReason.HAS_PERSON_SCHEMA,
            )

        if page.has_product_schema:
            self._add(
                scores,
                reasons,
                PageType.PRODUCT,
                0.90,
                ClassificationReason.HAS_PRODUCT_SCHEMA,
            )

        if page.has_local_business_schema:
            self._add(
                scores,
                reasons,
                PageType.LOCATION,
                0.72,
                ClassificationReason.HAS_LOCAL_BUSINESS_SCHEMA,
            )
            self._add(
                scores,
                reasons,
                PageType.CONTACT,
                0.20,
                ClassificationReason.HAS_LOCAL_BUSINESS_SCHEMA,
            )

        if page.has_organization_schema:
            self._add(
                scores,
                reasons,
                PageType.ABOUT,
                0.28,
                ClassificationReason.HAS_ORGANIZATION_SCHEMA,
            )

        if page.has_breadcrumb_schema:
            self._add(
                scores,
                reasons,
                PageType.LISTING,
                0.08,
                ClassificationReason.HAS_BREADCRUMB_SCHEMA,
            )

        if page.has_course_schema:
            self._add(
                scores,
                reasons,
                PageType.PROGRAM,
                0.90,
                ClassificationReason.HAS_COURSE_SCHEMA,
            )

    def _apply_article_structure_rules(
        self,
        page: ParsedPage,
        path: str,
        scores: dict[PageType, float],
        reasons: dict[PageType, list[ClassificationReason]],
    ) -> None:
        if page.og_type is not None and page.og_type.lower() == "article":
            self._add(
                scores,
                reasons,
                PageType.BLOG,
                0.28,
                ClassificationReason.OG_TYPE_ARTICLE,
            )
            self._add(
                scores,
                reasons,
                PageType.NEWS,
                0.24,
                ClassificationReason.OG_TYPE_ARTICLE,
            )
            self._add(
                scores,
                reasons,
                PageType.GUIDE,
                0.12,
                ClassificationReason.OG_TYPE_ARTICLE,
            )

        if page.has_article_tag:
            self._add(
                scores,
                reasons,
                PageType.BLOG,
                0.20,
                ClassificationReason.HAS_ARTICLE_TAG,
            )
            self._add(
                scores,
                reasons,
                PageType.NEWS,
                0.18,
                ClassificationReason.HAS_ARTICLE_TAG,
            )
            self._add(
                scores,
                reasons,
                PageType.GUIDE,
                0.12,
                ClassificationReason.HAS_ARTICLE_TAG,
            )

        if page.has_time_tag:
            self._add(
                scores,
                reasons,
                PageType.BLOG,
                0.12,
                ClassificationReason.HAS_TIME_TAG,
            )
            self._add(
                scores,
                reasons,
                PageType.NEWS,
                0.14,
                ClassificationReason.HAS_TIME_TAG,
            )
            self._add(
                scores,
                reasons,
                PageType.EVENT,
                0.10,
                ClassificationReason.HAS_TIME_TAG,
            )

        if page.has_publish_date:
            self._add(
                scores,
                reasons,
                PageType.BLOG,
                0.16,
                ClassificationReason.HAS_PUBLISH_DATE,
            )
            self._add(
                scores,
                reasons,
                PageType.NEWS,
                0.20,
                ClassificationReason.HAS_PUBLISH_DATE,
            )

        if page.has_author_meta:
            self._add(
                scores,
                reasons,
                PageType.BLOG,
                0.12,
                ClassificationReason.HAS_AUTHOR_META,
            )
            self._add(
                scores,
                reasons,
                PageType.NEWS,
                0.08,
                ClassificationReason.HAS_AUTHOR_META,
            )
            self._add(
                scores,
                reasons,
                PageType.PROFILE,
                0.08,
                ClassificationReason.HAS_AUTHOR_META,
            )

        if page.has_article_class_hint:
            self._add(
                scores,
                reasons,
                PageType.BLOG,
                0.12,
                ClassificationReason.HAS_ARTICLE_CLASS_HINT,
            )
            self._add(
                scores,
                reasons,
                PageType.NEWS,
                0.08,
                ClassificationReason.HAS_ARTICLE_CLASS_HINT,
            )

        if page.has_breadcrumb_blog_hint:
            self._add(
                scores,
                reasons,
                PageType.BLOG,
                0.14,
                ClassificationReason.HAS_BREADCRUMB_BLOG_HINT,
            )
            self._add(
                scores,
                reasons,
                PageType.NEWS,
                0.14,
                ClassificationReason.HAS_BREADCRUMB_BLOG_HINT,
            )

        if self._URL_DATE_PATTERN.search(path) is not None:
            self._add(
                scores,
                reasons,
                PageType.BLOG,
                0.15,
                ClassificationReason.HAS_URL_DATE_PATTERN,
            )
            self._add(
                scores,
                reasons,
                PageType.NEWS,
                0.15,
                ClassificationReason.HAS_URL_DATE_PATTERN,
            )

    def _apply_content_term_rules(
        self,
        page: ParsedPage,
        scores: dict[PageType, float],
        reasons: dict[PageType, list[ClassificationReason]],
    ) -> None:
        if page.has_contact_terms:
            self._add(
                scores,
                reasons,
                PageType.CONTACT,
                0.12,
                ClassificationReason.CONTENT_CONTACT_TERMS,
            )

        if page.has_about_terms:
            self._add(
                scores,
                reasons,
                PageType.ABOUT,
                0.12,
                ClassificationReason.CONTENT_ABOUT_TERMS,
            )

        if page.has_faq_terms:
            self._add(
                scores,
                reasons,
                PageType.FAQ,
                0.08,
                ClassificationReason.CONTENT_FAQ_TERMS,
            )

        if page.has_legal_terms:
            self._add(
                scores,
                reasons,
                PageType.LEGAL,
                0.05,
                ClassificationReason.CONTENT_LEGAL_TERMS,
            )

        if page.has_service_terms:
            self._add(
                scores,
                reasons,
                PageType.SERVICE,
                0.22,
                ClassificationReason.CONTENT_SERVICE_TERMS,
            )

        if page.has_product_terms:
            self._add(
                scores,
                reasons,
                PageType.PRODUCT,
                0.22,
                ClassificationReason.CONTENT_PRODUCT_TERMS,
            )

        if page.has_location_terms:
            self._add(
                scores,
                reasons,
                PageType.LOCATION,
                0.24,
                ClassificationReason.CONTENT_LOCATION_TERMS,
            )

        if page.has_career_terms:
            self._add(
                scores,
                reasons,
                PageType.CAREER,
                0.08,
                ClassificationReason.CONTENT_CAREER_TERMS,
            )

        if page.has_profile_terms:
            self._add(
                scores,
                reasons,
                PageType.PROFILE,
                0.20,
                ClassificationReason.CONTENT_PROFILE_TERMS,
            )

        if page.has_event_terms:
            self._add(
                scores,
                reasons,
                PageType.EVENT,
                0.24,
                ClassificationReason.CONTENT_EVENT_TERMS,
            )

        if page.has_program_terms:
            self._add(
                scores,
                reasons,
                PageType.PROGRAM,
                0.22,
                ClassificationReason.CONTENT_PROGRAM_TERMS,
            )

        if page.has_document_terms:
            self._add(
                scores,
                reasons,
                PageType.DOCUMENT,
                0.20,
                ClassificationReason.CONTENT_DOCUMENT_TERMS,
            )

    def _apply_quality_rules(
        self,
        page: ParsedPage,
        scores: dict[PageType, float],
        reasons: dict[PageType, list[ClassificationReason]],
    ) -> None:
        if page.word_count >= 700:
            self._add(
                scores,
                reasons,
                PageType.BLOG,
                0.08,
                ClassificationReason.LONG_FORM_CONTENT,
            )
            self._add(
                scores,
                reasons,
                PageType.GUIDE,
                0.12,
                ClassificationReason.LONG_FORM_CONTENT,
            )
            self._add(
                scores,
                reasons,
                PageType.SERVICE,
                0.04,
                ClassificationReason.LONG_FORM_CONTENT,
            )
            self._add(
                scores,
                reasons,
                PageType.PROGRAM,
                0.04,
                ClassificationReason.LONG_FORM_CONTENT,
            )

        if page.h2_count >= 3 or page.h3_count >= 5:
            self._add(
                scores,
                reasons,
                PageType.BLOG,
                0.08,
                ClassificationReason.MANY_HEADINGS,
            )
            self._add(
                scores,
                reasons,
                PageType.GUIDE,
                0.12,
                ClassificationReason.MANY_HEADINGS,
            )
            self._add(
                scores,
                reasons,
                PageType.SERVICE,
                0.04,
                ClassificationReason.MANY_HEADINGS,
            )

        if page.word_count < 150:
            for page_type in (
                PageType.BLOG,
                PageType.NEWS,
                PageType.GUIDE,
                PageType.SERVICE,
                PageType.PROGRAM,
                PageType.PROFILE,
                PageType.EVENT,
            ):
                scores[page_type] -= 0.25

                if ClassificationReason.LOW_WORD_COUNT not in reasons[page_type]:
                    reasons[page_type].append(ClassificationReason.LOW_WORD_COUNT)

    def _apply_conflict_rules(
        self,
        scores: dict[PageType, float],
        reasons: dict[PageType, list[ClassificationReason]],
    ) -> None:
        if scores[PageType.TECHNICAL] >= 0.80:
            self._suppress_all_except(scores, PageType.TECHNICAL, keep_factor=0.25)
            return

        if scores[PageType.AUTH] >= 0.80:
            self._suppress_all_except(scores, PageType.AUTH, keep_factor=0.35)
            return

        if scores[PageType.CHECKOUT] >= 0.80:
            self._suppress_all_except(scores, PageType.CHECKOUT, keep_factor=0.35)
            return

        if scores[PageType.SEARCH] >= 0.75:
            self._suppress_all_except(scores, PageType.SEARCH, keep_factor=0.40)
            return

        if scores[PageType.LEGAL] >= 0.85:
            self._suppress_all_except(scores, PageType.LEGAL, keep_factor=0.35)
            return

        if scores[PageType.CONTACT] >= 0.75:
            self._suppress_all_except(scores, PageType.CONTACT, keep_factor=0.50)

        if scores[PageType.FAQ] < 0.70:
            scores[PageType.FAQ] *= 0.75

        if scores[PageType.CAREER] < 0.60:
            scores[PageType.CAREER] *= 0.70

        if scores[PageType.LISTING] >= 0.55:
            for page_type in (
                PageType.BLOG,
                PageType.NEWS,
                PageType.GUIDE,
                PageType.PROFILE,
                PageType.PROGRAM,
            ):
                scores[page_type] *= 0.75

        if scores[PageType.NEWS] >= 0.55 and scores[PageType.BLOG] < 0.75:
            scores[PageType.BLOG] *= 0.85

        if scores[PageType.BLOG] >= 0.70 and scores[PageType.NEWS] < 0.70:
            scores[PageType.NEWS] *= 0.85

    def _resolve_page_type(self, scores: dict[PageType, float]) -> PageType:
        ranked = self._rank_scores(scores)
        best_page_type, best_score = ranked[0]
        second_score = ranked[1][1] if len(ranked) > 1 else 0.0

        if best_score < self.UNKNOWN_THRESHOLD:
            return PageType.UNKNOWN

        if (
            best_score < self.STRONG_CONFIDENCE_THRESHOLD
            and best_score - second_score < self.AMBIGUITY_MARGIN
        ):
            return PageType.UNKNOWN

        return best_page_type

    def _best_known_page_type(self, scores: dict[PageType, float]) -> PageType:
        return self._rank_scores(scores)[0][0]

    def _rank_scores(self, scores: dict[PageType, float]) -> list[tuple[PageType, float]]:
        return sorted(
            scores.items(),
            key=lambda item: (
                item[1],
                self._priority(item[0]),
            ),
            reverse=True,
        )

    def _priority(self, page_type: PageType) -> int:
        priorities: dict[PageType, int] = {
            PageType.TECHNICAL: 100,
            PageType.AUTH: 95,
            PageType.CHECKOUT: 95,
            PageType.SEARCH: 90,
            PageType.LEGAL: 88,
            PageType.CONTACT: 86,
            PageType.FAQ: 80,
            PageType.DOCUMENT: 78,
            PageType.PRODUCT: 76,
            PageType.LOCATION: 74,
            PageType.EVENT: 72,
            PageType.PROGRAM: 70,
            PageType.NEWS: 68,
            PageType.BLOG: 66,
            PageType.GUIDE: 64,
            PageType.SERVICE: 62,
            PageType.ABOUT: 60,
            PageType.PROFILE: 58,
            PageType.CAREER: 56,
            PageType.LISTING: 50,
            PageType.HOMEPAGE: 40,
            PageType.UNKNOWN: 0,
        }

        return priorities.get(page_type, 0)

    def _empty_scores(self) -> dict[PageType, float]:
        return {page_type: 0.0 for page_type in PageType}

    def _empty_reasons(self) -> dict[PageType, list[ClassificationReason]]:
        return {page_type: [] for page_type in PageType}

    def _add(
        self,
        scores: dict[PageType, float],
        reasons: dict[PageType, list[ClassificationReason]],
        page_type: PageType,
        amount: float,
        reason: ClassificationReason,
    ) -> None:
        scores[page_type] += amount

        if reason not in reasons[page_type]:
            reasons[page_type].append(reason)

    def _suppress_all_except(
        self,
        scores: dict[PageType, float],
        dominant_page_type: PageType,
        keep_factor: float,
    ) -> None:
        for page_type in scores:
            if page_type != dominant_page_type:
                scores[page_type] *= keep_factor

    def _normalized_url_path(self, url: str) -> str:
        parsed_url = urlparse(url)
        return parsed_url.path.lower().strip()

    def _contains_any(self, value: str, hints: tuple[str, ...]) -> bool:
        path = value.lower().strip("/")
        segments = {
            segment
            for segment in path.split("/")
            if segment
        }

        for hint in hints:
            normalized_hint = hint.lower().strip("/")

            if not normalized_hint:
                continue

            if normalized_hint in segments:
                return True

            if "-" in normalized_hint or "_" in normalized_hint:
                if normalized_hint in segments:
                    return True

                normalized_hint_as_path = normalized_hint.replace("-", "/").replace("_", "/")
                if f"/{normalized_hint_as_path}/" in f"/{path}/":
                    return True

        return False

    def _clamp(self, value: float) -> float:
        return max(0.0, min(value, 1.0))