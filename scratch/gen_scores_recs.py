from __future__ import annotations

import sys
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from scratch.builder_utils import make_article, validate_catalog
from scratch.articles_scores_en import SCORES_EN
from scratch.articles_scores_de import SCORES_DE
from scratch.articles_recs_en import RECS_EN
from scratch.articles_recs_de import RECS_DE

def main():
    print("Generating Scores articles (EN)...")
    for art in SCORES_EN:
        make_article(art["category"], art["metadata"], art["body"])

    print("Generating Scores articles (DE)...")
    for art in SCORES_DE:
        make_article(art["category"], art["metadata"], art["body"])

    print("Generating Recommendations articles (EN)...")
    for art in RECS_EN:
        make_article(art["category"], art["metadata"], art["body"])

    print("Generating Recommendations articles (DE)...")
    for art in RECS_DE:
        make_article(art["category"], art["metadata"], art["body"])

    print("\nValidating all generated articles in product-help/content (scores & recommendations)...")
    counts = validate_catalog("product-help/content", categories=["scores", "recommendations"])
    print(f"Total articles validated: {counts}")
    assert counts.get("en", 0) == 28, f"Expected 28 EN articles, found {counts.get('en')}"
    assert counts.get("de", 0) == 28, f"Expected 28 DE articles, found {counts.get('de')}"
    print("All 56 articles (28 EN + 28 DE) successfully generated and validated!")

if __name__ == "__main__":
    main()
