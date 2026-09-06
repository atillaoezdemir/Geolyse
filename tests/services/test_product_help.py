import pytest

from packages.core.product_help.actions import ACTION_REGISTRY
from packages.core.product_help.loader import load_help_articles
from packages.core.product_help.selector import select_articles


def test_product_help_catalog_loads_and_validates() -> None:
    catalog = load_help_articles()

    assert "en" in catalog
    assert "de" in catalog
    assert len(catalog["en"]) == 182
    assert len(catalog["de"]) == 182
    assert all(action_id in ACTION_REGISTRY for article in catalog["en"].values() for action_id in article.metadata.actions)
    assert all(action_id in ACTION_REGISTRY for article in catalog["de"].values() for action_id in article.metadata.actions)


def test_selector_returns_create_project_article() -> None:
    catalog = load_help_articles()

    selected = select_articles(catalog["en"], "How do I create a new project?", context="global")

    assert selected
    assert selected[0].id == "create-project"


@pytest.mark.parametrize(
    ("query", "expected_article_id"),
    [
        ("What does my project status mean?", "project-status"),
        ("How do I archive a project in GEOlyse?", "archive-project"),
        ("How do I permanently delete a project and all its data?", "delete-project"),
        ("What are the 6 canonical evaluation criteria?", "glossary"),
    ],
)
def test_selector_returns_the_article_that_offered_an_exact_suggested_prompt(
    query: str, expected_article_id: str
) -> None:
    catalog = load_help_articles()

    selected = select_articles(catalog["en"], query, context="global")

    assert selected
    assert selected[0].id == expected_article_id


def test_selector_ignores_shared_single_word_keywords() -> None:
    catalog = load_help_articles()

    selected = select_articles(catalog["en"], "What does my project status mean?", context="global")

    assert selected
    assert selected[0].id == "project-status"


def test_selector_returns_no_article_for_an_unmatched_question() -> None:
    catalog = load_help_articles()

    selected = select_articles(catalog["en"], "What is the capital of Mars?", context="global")

    assert selected == []
