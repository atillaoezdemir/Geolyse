from __future__ import annotations

import re
from dataclasses import dataclass

from bs4 import BeautifulSoup
from bs4.element import Tag

@dataclass(frozen=True)
class PageContentExtract:
    h1: str | None
    first_500_words: str


REMOVE_SELECTORS: tuple[str, ...] = (
    "script",
    "style",
    "noscript",
    "svg",
    "nav",
    "header",
    "footer",
    "form",
    "button",
    "aside",
    ".skiplinks",
    ".skip-links",
    ".skip-link",
    ".sr-only",
    ".visually-hidden",
    ".breadcrumb",
    ".breadcrumbs",
    ".navigation",
    ".main-navigation",
    ".service-navigation",
    ".language-navigation",
    ".search",
)

MAIN_CONTENT_SELECTORS: tuple[str, ...] = (
    "main",
    "[role='main']",
    "article",
    "#content",
    "#main",
    ".content",
    ".main-content",
    ".page-content",
    ".bodytext",
    ".ce-bodytext",
)

BOILERPLATE_PHRASES: tuple[str, ...] = (
    "Zum Inhalt wechseln",
    "Zum Hauptmenü wechseln",
    "Zum Hauptmenu wechseln",
    "Zum Navigationspfad wechseln",
    "Zur Suche wechseln",
    "Zur Sprachauswahl wechseln",
    "Zur Servicenavigation wechseln",
)


def extract_page_content(
    html: str,
    max_words: int = 500,
) -> PageContentExtract:
    soup = BeautifulSoup(html, "html.parser")

    # H1'i önce raw HTML üzerinden alıyoruz.
    # Çünkü bazı sayfalarda h1 temizleme sırasında kaldırılan alanlarda olabilir.
    h1 = _extract_h1(root=soup)

    if h1 is None:
        h1 = _extract_title_fallback(soup=soup)

    _remove_unwanted_nodes(soup=soup)

    main_content = _find_main_content(soup=soup)

    text = _extract_text(root=main_content)

    if _word_count(text) < 20:
        text = _extract_text(root=soup)

    cleaned_text = _clean_text(text=text)

    if h1 is not None:
        cleaned_text = _start_text_at_h1(
            text=cleaned_text,
            h1=h1,
        )

    first_500_words = _first_words(
        text=cleaned_text,
        max_words=max_words,
    )

    return PageContentExtract(
        h1=h1,
        first_500_words=first_500_words,
    )


def _remove_unwanted_nodes(soup: BeautifulSoup) -> None:
    for selector in REMOVE_SELECTORS:
        for node in soup.select(selector):
            node.decompose()


def _find_main_content(soup: BeautifulSoup) -> Tag | BeautifulSoup:
    for selector in MAIN_CONTENT_SELECTORS:
        node = soup.select_one(selector)

        if isinstance(node, Tag):
            return node

    if soup.body is not None:
        return soup.body

    return soup


def _extract_h1(root: Tag | BeautifulSoup) -> str | None:
    h1_node = root.find("h1")

    if h1_node is None:
        return None

    text = h1_node.get_text(
        separator=" ",
        strip=True,
    )

    cleaned_text = _normalize_whitespace(text)

    return cleaned_text or None


def _extract_text(root: Tag | BeautifulSoup) -> str:
    text = root.get_text(
        separator=" ",
        strip=True,
    )

    return _normalize_whitespace(text)


def _clean_text(text: str) -> str:
    cleaned_text = _normalize_whitespace(text)

    for phrase in BOILERPLATE_PHRASES:
        cleaned_text = re.sub(
            pattern=re.escape(phrase),
            repl=" ",
            string=cleaned_text,
            flags=re.IGNORECASE,
        )

    cleaned_text = _normalize_whitespace(cleaned_text)

    return cleaned_text


def _start_text_at_h1(
    text: str,
    h1: str,
) -> str:
    normalized_text = text.casefold()
    normalized_h1 = h1.casefold()

    index = normalized_text.find(normalized_h1)

    if index >= 0:
        return text[index:]

    h1_words = h1.split()

    if len(h1_words) >= 3:
        shorter_h1 = " ".join(h1_words[:3]).casefold()
        shorter_index = normalized_text.find(shorter_h1)

        if shorter_index >= 0:
            return text[shorter_index:]

    return text


def _first_words(
    text: str,
    max_words: int,
) -> str:
    words = text.split()
    return " ".join(words[:max_words])


def _word_count(text: str) -> int:
    return len(text.split())


def _normalize_whitespace(value: str) -> str:
    return " ".join(value.split()).strip()


def _extract_title_fallback(soup: BeautifulSoup) -> str | None:
    og_title = soup.find("meta", property="og:title")

    if isinstance(og_title, Tag):
        content = og_title.get("content")

        if isinstance(content, str):
            cleaned_content = _normalize_whitespace(content)

            if cleaned_content:
                return cleaned_content

    if soup.title is None:
        return None

    title_text = soup.title.get_text(
        separator=" ",
        strip=True,
    )

    cleaned_title = _normalize_whitespace(title_text)

    return cleaned_title or None