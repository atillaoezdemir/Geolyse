from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Any
from urllib.parse import urljoin, urlsplit, urlunsplit

from bs4 import BeautifulSoup, Tag


JSON_LD_MIME_TYPE = "application/ld+json"


def normalize_url(value: str | None) -> str | None:
    """Comparable form of a URL: lower-case host, no fragment, no trailing slash."""
    if not value:
        return None
    parts = urlsplit(value.strip())
    if not parts.netloc and not parts.path:
        return None
    path = parts.path.rstrip("/") or "/"
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), path, parts.query, ""))


@dataclass(frozen=True)
class HreflangLink:
    hreflang: str
    href: str
    normalized_href: str | None

    @property
    def language(self) -> str:
        return self.hreflang.split("-")[0].lower()


@dataclass(frozen=True)
class PageDocument:
    """Everything the detectors need from one HTML document, parsed exactly once."""

    url: str
    normalized_url: str | None
    declared_language: str | None
    hreflang_links: list[HreflangLink] = field(default_factory=list)
    json_ld_script_count: int = 0
    json_ld_documents: list[Any] = field(default_factory=list)
    json_ld_parse_errors: list[str] = field(default_factory=list)
    json_ld_types: list[str] = field(default_factory=list)
    structured_data_formats: list[str] = field(default_factory=list)
    text: str = ""

    @classmethod
    def from_html(cls, *, url: str, html: str | None) -> PageDocument:
        soup = BeautifulSoup(html or "", "html.parser")
        json_ld_documents, json_ld_parse_errors, script_count = _read_json_ld(soup)
        return cls(
            url=url,
            normalized_url=normalize_url(url),
            declared_language=_read_declared_language(soup),
            hreflang_links=_read_hreflang_links(soup, base_url=url),
            json_ld_script_count=script_count,
            json_ld_documents=json_ld_documents,
            json_ld_parse_errors=json_ld_parse_errors,
            json_ld_types=_collect_types(json_ld_documents),
            structured_data_formats=_read_structured_data_formats(soup, script_count),
            text=soup.get_text(" ", strip=True),
        )

    def has_json_ld_type(self, type_name: str) -> bool:
        return type_name.lower() in {value.lower() for value in self.json_ld_types}


def _read_declared_language(soup: BeautifulSoup) -> str | None:
    html_tag = soup.find("html")
    if not isinstance(html_tag, Tag):
        return None
    declared = html_tag.get("lang")
    if not isinstance(declared, str):
        return None
    declared = declared.strip().lower()
    return declared or None


def _read_hreflang_links(soup: BeautifulSoup, base_url: str) -> list[HreflangLink]:
    links: list[HreflangLink] = []
    seen: set[tuple[str, str]] = set()
    for tag in soup.find_all("link", attrs={"rel": True, "hreflang": True}):
        if not isinstance(tag, Tag):
            continue
        rel = tag.get("rel")
        rel_values = rel if isinstance(rel, list) else [str(rel)]
        if not any(value.lower() == "alternate" for value in rel_values):
            continue
        hreflang = tag.get("hreflang")
        href = tag.get("href")
        if not isinstance(hreflang, str) or not isinstance(href, str):
            continue
        hreflang = hreflang.strip().lower()
        href = urljoin(base_url, href.strip())
        if not hreflang or not href or (hreflang, href) in seen:
            continue
        seen.add((hreflang, href))
        links.append(
            HreflangLink(hreflang=hreflang, href=href, normalized_href=normalize_url(href))
        )
    return links


def _read_json_ld(soup: BeautifulSoup) -> tuple[list[Any], list[str], int]:
    documents: list[Any] = []
    errors: list[str] = []
    scripts = [
        script
        for script in soup.find_all("script", attrs={"type": JSON_LD_MIME_TYPE})
        if isinstance(script, Tag)
    ]
    for script in scripts:
        raw = script.string or script.get_text(strip=True)
        if not raw:
            errors.append("empty script block")
            continue
        try:
            documents.append(json.loads(raw))
        except json.JSONDecodeError as exc:
            errors.append(str(exc))
    return documents, errors, len(scripts)


def _read_structured_data_formats(soup: BeautifulSoup, json_ld_script_count: int) -> list[str]:
    formats: list[str] = []
    if json_ld_script_count:
        formats.append("json_ld")
    if soup.find(attrs={"itemscope": True}) or soup.find(attrs={"itemtype": True}):
        formats.append("microdata")
    if soup.find(attrs={"typeof": True}) or soup.find(attrs={"vocab": True}):
        formats.append("rdfa")
    return formats


def _collect_types(documents: list[Any]) -> list[str]:
    types: set[str] = set()
    stack: list[Any] = list(documents)
    while stack:
        node = stack.pop()
        if isinstance(node, dict):
            declared = node.get("@type")
            if isinstance(declared, str):
                types.add(declared)
            elif isinstance(declared, list):
                types.update(value for value in declared if isinstance(value, str))
            stack.extend(node.values())
        elif isinstance(node, list):
            stack.extend(node)
    return sorted(types)
