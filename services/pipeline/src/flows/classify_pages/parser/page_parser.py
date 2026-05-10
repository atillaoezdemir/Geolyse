from __future__ import annotations

import json
import re
from typing import Any

from bs4 import BeautifulSoup
from bs4.element import Tag

from flows.classify_pages.models.parsed_page import ParsedPage


class PageParser:
    _DATE_PATTERN: re.Pattern[str] = re.compile(
        r"\b("
        r"\d{4}-\d{2}-\d{2}"
        r"|"
        r"\d{1,2}\.\d{1,2}\.\d{4}"
        r"|"
        r"\d{1,2}/\d{1,2}/\d{4}"
        r"|"
        r"\d{1,2}\.\s*"
        r"(Januar|Februar|März|Maerz|April|Mai|Juni|Juli|August|September|Oktober|November|Dezember)"
        r"\s+\d{4}"
        r")\b",
        re.IGNORECASE,
    )

    _ARTICLE_CLASS_HINTS: tuple[str, ...] = (
        "article",
        "blog",
        "post",
        "news",
        "entry",
        "story",
        "meldung",
        "presse",
        "aktuelles",
    )

    _BLOG_BREADCRUMB_HINTS: tuple[str, ...] = (
        "blog",
        "news",
        "aktuelles",
        "einblick",
        "meldung",
        "meldungen",
        "presse",
        "neuigkeiten",
        "artikel",
        "beitrag",
        "ratgeber",
        "wissen",
    )

    _JSONLD_ARTICLE_FIELDS: tuple[str, ...] = (
        "headline",
        "datePublished",
        "dateModified",
        "author",
        "publisher",
        "mainEntityOfPage",
    )

    _MAIN_CONTENT_SELECTORS: tuple[str, ...] = (
        "main",
        "article",
        '[role="main"]',
        "#main",
        "#content",
        "#page-content",
        ".main",
        ".content",
        ".main-content",
        ".page-content",
        ".site-content",
        ".entry-content",
        ".post-content",
        ".article-content",
        ".tx-content",
    )

    _BOILERPLATE_TAGS: tuple[str, ...] = (
        "script",
        "style",
        "noscript",
        "header",
        "footer",
        "nav",
        "aside",
    )

    _BOILERPLATE_CLASS_OR_ID_PATTERN: re.Pattern[str] = re.compile(
        r"("
        r"cookie|consent|banner|navigation|navbar|nav-|menu|breadcrumb|"
        r"sidebar|footer|header|social|share|pagination|language|"
        r"skiplink|skip-link|meta-nav|service-nav|search"
        r")",
        re.IGNORECASE,
    )

    _CONTACT_TERMS: tuple[str, ...] = (
        "contact us",
        "get in touch",
        "contact form",
        "phone number",
        "email address",
        "kontaktformular",
        "telefonnummer",
        "e-mail-adresse",
        "kontakt",
    )

    _ABOUT_TERMS: tuple[str, ...] = (
        "about us",
        "who we are",
        "our story",
        "mission",
        "vision",
        "über uns",
        "ueber uns",
        "wer wir sind",
        "geschichte",
    )

    _FAQ_TERMS: tuple[str, ...] = (
        "frequently asked questions",
        "questions and answers",
        "faq",
        "faqs",
        "häufige fragen",
        "haeufige fragen",
        "fragen und antworten",
    )

    _LEGAL_TERMS: tuple[str, ...] = (
        "privacy policy",
        "terms and conditions",
        "terms of service",
        "legal notice",
        "datenschutzerklärung",
        "datenschutzerklaerung",
        "nutzungsbedingungen",
        "haftungsausschluss",
        "impressum",
    )

    _SERVICE_TERMS: tuple[str, ...] = (
        "our services",
        "services",
        "solutions",
        "consulting",
        "what we do",
        "leistungen",
        "lösungen",
        "loesungen",
        "beratung",
        "was wir tun",
        "angebot",
    )

    _PRODUCT_TERMS: tuple[str, ...] = (
        "product",
        "products",
        "pricing",
        "subscription",
        "add to cart",
        "produkt",
        "produkte",
        "preise",
        "tarife",
        "warenkorb",
    )

    _LOCATION_TERMS: tuple[str, ...] = (
        "opening hours",
        "directions",
        "near me",
        "location",
        "locations",
        "standort",
        "standorte",
        "anfahrt",
        "öffnungszeiten",
        "oeffnungszeiten",
    )

    _CAREER_TERMS: tuple[str, ...] = (
        "career",
        "careers",
        "jobs",
        "job openings",
        "vacancy",
        "vacancies",
        "hiring",
        "join our team",
        "work with us",
        "karriere",
        "stellenangebote",
        "offene stellen",
        "jobangebote",
        "jobangebot",
    )

    _PROFILE_TERMS: tuple[str, ...] = (
        "profile",
        "author",
        "team member",
        "speaker",
        "expert",
        "profil",
        "autor",
        "mitarbeiter",
        "sprecher",
        "experte",
    )

    _EVENT_TERMS: tuple[str, ...] = (
        "event",
        "events",
        "webinar",
        "conference",
        "workshop",
        "seminar",
        "veranstaltung",
        "veranstaltungen",
        "konferenz",
        "tagung",
        "termin",
    )

    _PROGRAM_TERMS: tuple[str, ...] = (
        "program",
        "programme",
        "course",
        "degree",
        "bachelor",
        "master",
        "study",
        "studium",
        "studiengang",
        "abschluss",
        "lehre",
        "weiterbildung",
    )

    _DOCUMENT_TERMS: tuple[str, ...] = (
        "download",
        "document",
        "pdf",
        "form",
        "guideline",
        "policy",
        "report",
        "dokument",
        "formular",
        "richtlinie",
        "ordnung",
        "bericht",
    )

    def parse(self, url: str, html: str) -> ParsedPage:
        full_soup = BeautifulSoup(html, "html.parser")
        content_soup = self._extract_content_soup(html)

        title = self._extract_title(full_soup)
        text_content = self._extract_text(content_soup)
        normalized_text = text_content.lower()

        jsonld_items = self._extract_jsonld_items(full_soup)
        jsonld_types = self._extract_jsonld_types_from_items(jsonld_items)
        jsonld_types_lower = {item.lower() for item in jsonld_types}

        og_type = self._extract_meta_content(full_soup, "property", "og:type")

        return ParsedPage(
            url=url,
            title=title,
            text_content=text_content,
            h1_count=len(content_soup.find_all("h1")),
            h2_count=len(content_soup.find_all("h2")),
            h3_count=len(content_soup.find_all("h3")),
            word_count=len(text_content.split()),
            og_type=og_type,
            jsonld_types=jsonld_types,
            has_article_tag=full_soup.find("article") is not None,
            has_time_tag=full_soup.find("time") is not None,
            has_publish_date=self._has_publish_date(full_soup, text_content),
            has_author_meta=self._has_author_meta(full_soup),
            has_article_class_hint=self._has_article_class_hint(full_soup),
            has_breadcrumb_blog_hint=self._has_breadcrumb_blog_hint(full_soup),
            has_jsonld_article_fields=self._has_jsonld_article_fields(jsonld_items),
            has_faq_schema=self._has_jsonld_type(jsonld_types_lower, ("faqpage",)),
            has_event_schema=self._has_jsonld_type(jsonld_types_lower, ("event",)),
            has_person_schema=self._has_jsonld_type(jsonld_types_lower, ("person",)),
            has_product_schema=self._has_jsonld_type(jsonld_types_lower, ("product",)),
            has_local_business_schema=self._has_jsonld_type(
                jsonld_types_lower,
                (
                    "localbusiness",
                    "restaurant",
                    "store",
                    "medicalbusiness",
                    "dentist",
                    "physician",
                    "legalservice",
                    "professionalservice",
                ),
            ),
            has_organization_schema=self._has_jsonld_type(
                jsonld_types_lower,
                ("organization", "corporation", "educationalorganization"),
            ),
            has_breadcrumb_schema=self._has_jsonld_type(jsonld_types_lower, ("breadcrumblist",)),
            has_course_schema=self._has_jsonld_type(jsonld_types_lower, ("course",)),
            has_contact_terms=self._contains_any_term(normalized_text, self._CONTACT_TERMS),
            has_about_terms=self._contains_any_term(normalized_text, self._ABOUT_TERMS),
            has_faq_terms=self._contains_any_term(normalized_text, self._FAQ_TERMS),
            has_legal_terms=self._contains_any_term(normalized_text, self._LEGAL_TERMS),
            has_service_terms=self._contains_any_term(normalized_text, self._SERVICE_TERMS),
            has_product_terms=self._contains_any_term(normalized_text, self._PRODUCT_TERMS),
            has_location_terms=self._contains_any_term(normalized_text, self._LOCATION_TERMS),
            has_career_terms=self._contains_any_term(normalized_text, self._CAREER_TERMS),
            has_profile_terms=self._contains_any_term(normalized_text, self._PROFILE_TERMS),
            has_event_terms=self._contains_any_term(normalized_text, self._EVENT_TERMS),
            has_program_terms=self._contains_any_term(normalized_text, self._PROGRAM_TERMS),
            has_document_terms=self._contains_any_term(normalized_text, self._DOCUMENT_TERMS),
        )

    def _extract_content_soup(self, html: str) -> BeautifulSoup:
        soup = BeautifulSoup(html, "html.parser")

        main_tag = self._find_best_main_content_tag(soup)
        if main_tag is not None:
            return BeautifulSoup(str(main_tag), "html.parser")

        self._remove_boilerplate(soup)
        return soup

    def _find_best_main_content_tag(self, soup: BeautifulSoup) -> Tag | None:
        candidates: list[Tag] = []

        for selector in self._MAIN_CONTENT_SELECTORS:
            selected_tags = soup.select(selector)

            for selected_tag in selected_tags:
                if isinstance(selected_tag, Tag):
                    candidates.append(selected_tag)

        if not candidates:
            return None

        best_candidate = max(
            candidates,
            key=lambda tag: len(tag.get_text(" ", strip=True)),
        )

        text_length = len(best_candidate.get_text(" ", strip=True))

        if text_length < 250:
            return None

        return best_candidate

    def _remove_boilerplate(self, soup: BeautifulSoup) -> None:
        for tag in soup.find_all(self._BOILERPLATE_TAGS):
            tag.decompose()

        candidates = soup.find_all(attrs={"class": self._BOILERPLATE_CLASS_OR_ID_PATTERN})
        for candidate in candidates:
            if isinstance(candidate, Tag):
                candidate.decompose()

        id_candidates = soup.find_all(attrs={"id": self._BOILERPLATE_CLASS_OR_ID_PATTERN})
        for candidate in id_candidates:
            if isinstance(candidate, Tag):
                candidate.decompose()

    def _extract_title(self, soup: BeautifulSoup) -> str | None:
        title_tag = soup.find("title")

        if title_tag is None:
            return None

        title = title_tag.get_text(strip=True)
        return title if title else None

    def _extract_text(self, soup: BeautifulSoup) -> str:
        for tag in soup.find_all(("script", "style", "noscript")):
            tag.decompose()

        return soup.get_text(" ", strip=True)

    def _extract_meta_content(
        self,
        soup: BeautifulSoup,
        attribute_name: str,
        attribute_value: str,
    ) -> str | None:
        meta_tag = soup.find("meta", attrs={attribute_name: attribute_value})

        if not isinstance(meta_tag, Tag):
            return None

        content = meta_tag.get("content")

        if not isinstance(content, str):
            return None

        normalized = content.strip()
        return normalized if normalized else None

    def _has_publish_date(
        self,
        soup: BeautifulSoup,
        text_content: str,
    ) -> bool:
        publish_meta_names: tuple[tuple[str, str], ...] = (
            ("property", "article:published_time"),
            ("property", "article:modified_time"),
            ("name", "date"),
            ("name", "publish_date"),
            ("name", "published_date"),
            ("name", "datePublished"),
            ("itemprop", "datePublished"),
            ("itemprop", "dateModified"),
        )

        for attr_name, attr_value in publish_meta_names:
            if self._extract_meta_content(soup, attr_name, attr_value) is not None:
                return True

        time_tag = soup.find("time")
        if isinstance(time_tag, Tag):
            datetime_value = time_tag.get("datetime")
            if isinstance(datetime_value, str) and datetime_value.strip():
                return True

        return self._DATE_PATTERN.search(text_content[:5000]) is not None

    def _has_author_meta(self, soup: BeautifulSoup) -> bool:
        author_meta_names: tuple[tuple[str, str], ...] = (
            ("name", "author"),
            ("property", "article:author"),
            ("itemprop", "author"),
        )

        for attr_name, attr_value in author_meta_names:
            if self._extract_meta_content(soup, attr_name, attr_value) is not None:
                return True

        author_elements = soup.find_all(
            attrs={
                "class": re.compile(
                    r"(author|autor|byline|verfasser)",
                    re.IGNORECASE,
                )
            }
        )

        return len(author_elements) > 0

    def _has_breadcrumb_blog_hint(self, soup: BeautifulSoup) -> bool:
        breadcrumb_candidates = soup.find_all(
            attrs={
                "class": re.compile(
                    r"(breadcrumb|breadcrumbs|breadcrumb-nav)",
                    re.IGNORECASE,
                )
            }
        )

        for candidate in breadcrumb_candidates:
            if not isinstance(candidate, Tag):
                continue

            text = candidate.get_text(" ", strip=True).lower()

            if any(hint in text for hint in self._BLOG_BREADCRUMB_HINTS):
                return True

        nav_candidates = soup.find_all("nav")

        for candidate in nav_candidates:
            if not isinstance(candidate, Tag):
                continue

            aria_label = candidate.get("aria-label")

            if isinstance(aria_label, str) and "breadcrumb" in aria_label.lower():
                text = candidate.get_text(" ", strip=True).lower()

                if any(hint in text for hint in self._BLOG_BREADCRUMB_HINTS):
                    return True

        return False

    def _has_article_class_hint(self, soup: BeautifulSoup) -> bool:
        pattern = re.compile(
            r"("
            + "|".join(re.escape(hint) for hint in self._ARTICLE_CLASS_HINTS)
            + r")",
            re.IGNORECASE,
        )

        class_candidates = soup.find_all(attrs={"class": pattern})
        if len(class_candidates) > 0:
            return True

        id_candidates = soup.find_all(attrs={"id": pattern})
        return len(id_candidates) > 0

    def _extract_jsonld_items(self, soup: BeautifulSoup) -> list[Any]:
        result: list[Any] = []

        scripts = soup.find_all("script", attrs={"type": "application/ld+json"})

        for script in scripts:
            if not isinstance(script, Tag):
                continue

            raw_json = script.string

            if raw_json is None:
                raw_json = script.get_text(strip=True)

            if not raw_json:
                continue

            try:
                parsed = json.loads(raw_json)
            except json.JSONDecodeError:
                continue

            result.append(parsed)

        return result

    def _extract_jsonld_types_from_items(self, items: list[Any]) -> list[str]:
        result: list[str] = []

        for item in items:
            result.extend(self._collect_jsonld_types(item))

        return sorted(set(result))

    def _collect_jsonld_types(self, value: Any) -> list[str]:
        types: list[str] = []

        if isinstance(value, dict):
            raw_type = value.get("@type")

            if isinstance(raw_type, str):
                types.append(raw_type)
            elif isinstance(raw_type, list):
                types.extend(item for item in raw_type if isinstance(item, str))

            for nested_value in value.values():
                if isinstance(nested_value, dict | list):
                    types.extend(self._collect_jsonld_types(nested_value))

        elif isinstance(value, list):
            for item in value:
                types.extend(self._collect_jsonld_types(item))

        return types

    def _has_jsonld_article_fields(self, items: list[Any]) -> bool:
        found_fields = 0

        for item in items:
            found_fields += self._count_jsonld_article_fields(item)

        return found_fields >= 2

    def _count_jsonld_article_fields(self, value: Any) -> int:
        if isinstance(value, dict):
            count = sum(1 for field in self._JSONLD_ARTICLE_FIELDS if field in value)

            for nested_value in value.values():
                if isinstance(nested_value, dict | list):
                    count += self._count_jsonld_article_fields(nested_value)

            return count

        if isinstance(value, list):
            return sum(self._count_jsonld_article_fields(item) for item in value)

        return 0

    def _has_jsonld_type(
        self,
        jsonld_types_lower: set[str],
        expected_types: tuple[str, ...],
    ) -> bool:
        for raw_type in jsonld_types_lower:
            normalized_type = raw_type.lower().strip()
            normalized_type = normalized_type.removeprefix("https://schema.org/")
            normalized_type = normalized_type.removeprefix("http://schema.org/")
            normalized_type = normalized_type.split("/")[-1]
            normalized_type = normalized_type.split("#")[-1]

            if normalized_type in expected_types:
                return True

        return False

    def _contains_any_term(self, text: str, terms: tuple[str, ...]) -> bool:
        for term in terms:
            normalized_term = term.lower().strip()

            if not normalized_term:
                continue

            if " " in normalized_term or "-" in normalized_term:
                if normalized_term in text:
                    return True
                continue

            pattern = re.compile(
                rf"(?<![\wäöüÄÖÜß]){re.escape(normalized_term)}(?![\wäöüÄÖÜß])",
                re.IGNORECASE,
            )

            if pattern.search(text) is not None:
                return True

        return False