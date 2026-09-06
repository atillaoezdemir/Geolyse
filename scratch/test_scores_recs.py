import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import yaml
from packages.core.product_help.actions import ACTION_REGISTRY
from packages.core.product_help.schemas import HelpArticleMetadata

REQUIRED_HEADINGS = ["Short answer", "Steps", "What happens next?", "Important notes"]

EXPECTED_SCORES_TOPICS = [
    "geo-score-overview",
    "understand-geo-score",
    "score-criteria",
    "coverage",
    "evidence",
    "coherence",
    "clarity",
    "authority",
    "citation",
    "low-score",
    "score-change",
    "score-history",
    "score-update-timing",
    "page-and-pdf-score-impact",
]

EXPECTED_RECS_TOPICS = [
    "recommendations-overview",
    "recommendation-priority",
    "recommendation-status",
    "mark-task-done",
    "dismiss-task",
    "reopen-task",
    "recommendation-evidence",
    "page-recommendations",
    "pdf-recommendations",
    "content-gaps",
    "citation-signals",
    "global-tasks",
    "sorting-and-filtering",
    "reanalyze-after-fix",
]

def test_all_56_articles():
    base = Path("product-help/content")
    articles_by_locale = {"en": {}, "de": {}}

    for locale in ["en", "de"]:
        # Verify scores
        for topic in EXPECTED_SCORES_TOPICS:
            file_path = base / locale / "scores" / f"{topic}.md"
            assert file_path.exists(), f"Missing file: {file_path}"
            articles_by_locale[locale][topic] = file_path

        # Verify recommendations
        for topic in EXPECTED_RECS_TOPICS:
            file_path = base / locale / "recommendations" / f"{topic}.md"
            assert file_path.exists(), f"Missing file: {file_path}"
            articles_by_locale[locale][topic] = file_path

        assert len(articles_by_locale[locale]) == 28

    # Now validate content, metadata, headings, word counts
    for locale, articles in articles_by_locale.items():
        for topic_id, path in articles.items():
            content = path.read_text(encoding="utf-8")
            assert content.startswith("---\n"), f"{path} missing frontmatter delimiter"
            parts = content[4:].split("\n---\n", 1)
            assert len(parts) == 2, f"{path} unclosed frontmatter"
            meta_raw, body = parts
            
            meta_dict = yaml.safe_load(meta_raw)
            meta = HelpArticleMetadata.parse_obj(meta_dict)
            
            assert meta.id == topic_id, f"{path}: id mismatch {meta.id} != {topic_id}"
            assert meta.locale == locale, f"{path}: locale mismatch {meta.locale} != {locale}"
            assert meta.version == 1, f"{path}: version != 1"
            assert meta.visibility.value == "authenticated"
            assert 1 <= len(meta.contexts) <= 4
            assert 3 <= len(meta.intents) <= 5
            assert 4 <= len(meta.keywords) <= 8
            assert 2 <= len(meta.suggested_prompts) <= 3
            assert 2 <= len(meta.related_articles) <= 3
            assert str(meta.last_reviewed) == "2026-09-05"
            
            for act in meta.actions:
                assert act in ACTION_REGISTRY, f"{path}: action '{act}' not in ACTION_REGISTRY"
                
            for rel in meta.related_articles:
                assert rel in articles, f"{path}: related article '{rel}' not found in locale '{locale}'"

            # Check headings
            body_clean = body.strip()
            headings = [line[3:].strip() for line in body_clean.splitlines() if line.startswith("## ")]
            assert headings == REQUIRED_HEADINGS, f"{path}: invalid headings {headings}"
            
            # Check word count
            words = body_clean.split()
            wc = len(words)
            assert 150 <= wc <= 350, f"{path}: word count {wc} outside [150, 350]"

    print("ALL 56 ARTICLES FULLY VALIDATED AND PASS ALL CONSTRAINTS!")

if __name__ == "__main__":
    test_all_56_articles()
