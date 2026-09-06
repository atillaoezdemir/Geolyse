"""Generation and validation script for Admin, Copilot, and Troubleshooting product help topics.

Generates 41 topics in English and German (82 files total) under product-help/content/.
Validates all articles using scratch.builder_utils and packages.core.product_help.loader.
"""
from __future__ import annotations

import sys
from pathlib import Path

from packages.core.product_help.loader import load_help_articles
from scratch.builder_utils import make_article, validate_catalog
from scratch.data_admin import ADMIN_ARTICLES
from scratch.data_copilot import COPILOT_ARTICLES
from scratch.data_troubleshooting import TROUBLESHOOTING_ARTICLES


def main() -> None:
    all_articles = ADMIN_ARTICLES + COPILOT_ARTICLES + TROUBLESHOOTING_ARTICLES
    print(f"Total topics to generate: {len(all_articles)} (82 files in en + de)")

    generated_files: list[Path] = []
    for entry in all_articles:
        category = entry["category"]
        for loc in ["en", "de"]:
            data = entry[loc]
            filepath = make_article(
                category=category,
                metadata=data["metadata"],
                body=data["body"],
                base_dir="product-help/content",
            )
            generated_files.append(filepath)

    print(f"\nSuccessfully wrote {len(generated_files)} files!")

    # Validate catalog using builder_utils
    print("\n--- Validating catalog with scratch.builder_utils.validate_catalog ---")
    counts = validate_catalog("product-help/content")
    print(f"Catalog counts: {counts}")

    # Validate generated categories using official core loader
    print("\n--- Validating generated categories with packages.core.product_help.loader.load_help_articles ---")
    import shutil
    import tempfile

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        for cat in ["admin", "copilot", "troubleshooting"]:
            for loc in ["en", "de"]:
                src = Path("product-help/content") / loc / cat
                dst = tmp / loc / cat
                if src.exists():
                    shutil.copytree(src, dst)
        catalog = load_help_articles(content_root=tmp)
        print(f"Loaded {len(catalog.get('en', {}))} EN articles and {len(catalog.get('de', {}))} DE articles.")
        assert len(catalog["en"]) == 41, f"Expected 41 EN articles, got {len(catalog['en'])}"
        assert len(catalog["de"]) == 41, f"Expected 41 DE articles, got {len(catalog['de'])}"

    print("\nAll 82 files generated and validated successfully!")


if __name__ == "__main__":
    main()
