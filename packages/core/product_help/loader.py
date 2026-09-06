from __future__ import annotations

from pathlib import Path

import yaml  # type: ignore[import-untyped]

from packages.core.product_help.actions import ACTION_REGISTRY
from packages.core.product_help.schemas import HelpArticle, HelpArticleMetadata


CONTENT_ROOT = Path(__file__).parent / "content"
REQUIRED_HEADINGS = ["Short answer", "Steps", "What happens next?", "Important notes"]


class HelpContentError(ValueError):
    pass


def load_help_articles(content_root: Path = CONTENT_ROOT) -> dict[str, dict[str, HelpArticle]]:
    articles: dict[str, dict[str, HelpArticle]] = {}
    for path in sorted(content_root.glob("*/*/*.md")):
        article = _load_article(path, content_root)
        locale_articles = articles.setdefault(article.metadata.locale, {})
        if article.id in locale_articles:
            raise HelpContentError(f"Duplicate article ID: {article.id}")
        locale_articles[article.id] = article
    if not articles:
        raise HelpContentError("No product-help articles found")
    _validate_cross_references(articles)
    return articles


def _load_article(path: Path, content_root: Path) -> HelpArticle:
    raw = path.read_text(encoding="utf-8")
    if not raw.startswith("---\n"):
        raise HelpContentError(f"{path}: missing frontmatter")
    try:
        raw_metadata, body = raw[4:].split("\n---\n", 1)
    except ValueError as exc:
        raise HelpContentError(f"{path}: unclosed frontmatter") from exc
    metadata_data = yaml.safe_load(raw_metadata)
    if not isinstance(metadata_data, dict):
        raise HelpContentError(f"{path}: frontmatter must be a mapping")
    try:
        metadata = HelpArticleMetadata.parse_obj(metadata_data)
    except ValueError as exc:
        raise HelpContentError(f"{path}: invalid metadata: {exc}") from exc
    expected_locale = path.relative_to(content_root).parts[0]
    if metadata.locale != expected_locale or metadata.id != path.stem:
        raise HelpContentError(f"{path}: locale or article ID does not match its path")
    headings = [line[3:] for line in body.splitlines() if line.startswith("## ")]
    if headings != REQUIRED_HEADINGS:
        raise HelpContentError(f"{path}: required headings are invalid")
    word_count = len(body.split())
    if not 150 <= word_count <= 350:
        raise HelpContentError(f"{path}: body must contain 150-350 words")
    return HelpArticle(metadata=metadata, body=body.strip(), path=str(path))


def _validate_cross_references(articles: dict[str, dict[str, HelpArticle]]) -> None:
    for locale, locale_articles in articles.items():
        for article in locale_articles.values():
            unknown_actions = set(article.metadata.actions) - set(ACTION_REGISTRY)
            if unknown_actions:
                raise HelpContentError(f"{article.path}: unknown actions {sorted(unknown_actions)}")
            unknown_related = set(article.metadata.related_articles) - set(locale_articles)
            if unknown_related:
                raise HelpContentError(
                    f"{article.path}: unknown related articles {sorted(unknown_related)}"
                )
