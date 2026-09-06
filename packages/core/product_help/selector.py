from __future__ import annotations

import re

from packages.core.product_help.schemas import HelpArticle


def select_articles(
    articles: dict[str, HelpArticle], query: str, *, context: str | None = None, limit: int = 3
) -> list[HelpArticle]:
    normalized = _normalize(query)

    # Suggested prompts are generated from this catalog. When a user clicks one, it must always
    # route back to the article that supplied it, even when broad terms such as "project status"
    # also occur in a related article.
    exact_prompt_matches = [
        article
        for article in articles.values()
        if any(_normalize(prompt) == normalized for prompt in article.metadata.suggested_prompts)
    ]
    if exact_prompt_matches:
        return _sort_by_context(exact_prompt_matches, context)[:limit]

    shared_single_keywords = _shared_single_keywords(articles)
    scored: list[tuple[int, HelpArticle]] = []
    for article in articles.values():
        score = 0
        for phrase in [*article.metadata.intents, *article.metadata.keywords, article.metadata.title]:
            normalized_phrase = _normalize(phrase)
            # Single generic words such as "project" and "status" are not a safe enough basis
            # for an answer when several articles use them. A multi-word intent is still allowed.
            if " " not in normalized_phrase and normalized_phrase in shared_single_keywords:
                continue
            if normalized_phrase and normalized_phrase in normalized:
                score += 8 if " " in normalized_phrase else 3
        if score:
            if context and context in article.metadata.contexts:
                score += 2
            scored.append((score, article))
    return [article for _, article in sorted(scored, key=lambda item: (-item[0], item[1].id))[:limit]]


def _sort_by_context(articles: list[HelpArticle], context: str | None) -> list[HelpArticle]:
    return sorted(
        articles,
        key=lambda article: (-(2 if context and context in article.metadata.contexts else 0), article.id),
    )


def _shared_single_keywords(articles: dict[str, HelpArticle]) -> set[str]:
    occurrences: dict[str, int] = {}
    for article in articles.values():
        for phrase in [*article.metadata.intents, *article.metadata.keywords, article.metadata.title]:
            normalized_phrase = _normalize(phrase)
            if normalized_phrase and " " not in normalized_phrase:
                occurrences[normalized_phrase] = occurrences.get(normalized_phrase, 0) + 1
    return {phrase for phrase, count in occurrences.items() if count > 1}


def _normalize(value: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s-]", " ", value.casefold())).strip()
