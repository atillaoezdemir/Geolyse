#!/usr/bin/env python3
"""
Comprehensive QA audit script for GEOlyse Product Help catalog.
Validates all 364 articles (182 EN, 182 DE) against:
- HelpArticleMetadata schema
- Exact 4 headings: ## Short answer, ## Steps, ## What happens next?, ## Important notes
- Word count strictly between 150 and 350 words
- Valid action IDs from ACTION_REGISTRY
- Valid related_articles cross-references within the same locale
- Canonical domain structure and file counts
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any
import yaml

# Ensure project root is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from packages.core.product_help.actions import ACTION_REGISTRY
from packages.core.product_help.schemas import HelpArticleMetadata
from packages.core.product_help.loader import REQUIRED_HEADINGS, load_help_articles, HelpContentError

EXPECTED_TOPIC_COUNT = 182
DOMAINS = [
    "general",
    "account",
    "projects",
    "urls",
    "analysis",
    "research",
    "scores",
    "recommendations",
    "reports",
    "benchmarks",
    "admin",
    "copilot",
    "troubleshooting",
]


def audit_catalog(content_root: Path) -> dict[str, Any]:
    report: dict[str, Any] = {
        "content_root": str(content_root),
        "total_files": 0,
        "en_count": 0,
        "de_count": 0,
        "domain_counts": {"en": {}, "de": {}},
        "errors": [],
        "warnings": [],
        "word_count_errors": [],
        "heading_errors": [],
        "schema_errors": [],
        "action_errors": [],
        "related_article_errors": [],
        "article_ids": {"en": set(), "de": set()},
        "word_counts": {"en": [], "de": []},
    }

    if not content_root.exists():
        report["errors"].append(f"Content directory does not exist: {content_root}")
        return report

    all_md_files = sorted(content_root.glob("*/*/*.md"))
    report["total_files"] = len(all_md_files)

    # First pass: load and inspect individual files
    articles_data: dict[str, dict[str, dict[str, Any]]] = {"en": {}, "de": {}}

    for file_path in all_md_files:
        rel_parts = file_path.relative_to(content_root).parts
        if len(rel_parts) != 3:
            report["errors"].append(f"{file_path}: Invalid path depth, expected <locale>/<domain>/<id>.md")
            continue

        locale, domain, filename = rel_parts
        article_id = file_path.stem

        if locale not in ("en", "de"):
            report["errors"].append(f"{file_path}: Invalid locale '{locale}', expected 'en' or 'de'")
            continue

        if locale == "en":
            report["en_count"] += 1
        else:
            report["de_count"] += 1

        report["domain_counts"][locale][domain] = report["domain_counts"][locale].get(domain, 0) + 1
        report["article_ids"][locale].add(article_id)

        # Read file
        try:
            raw = file_path.read_text(encoding="utf-8")
        except Exception as e:
            report["errors"].append(f"{file_path}: Cannot read file: {e}")
            continue

        if not raw.startswith("---\n"):
            report["schema_errors"].append(f"{file_path}: missing frontmatter start (---)")
            continue

        try:
            raw_metadata, body = raw[4:].split("\n---\n", 1)
        except ValueError:
            report["schema_errors"].append(f"{file_path}: unclosed frontmatter (missing closing ---)")
            continue

        try:
            metadata_dict = yaml.safe_load(raw_metadata)
        except Exception as e:
            report["schema_errors"].append(f"{file_path}: YAML parse error: {e}")
            continue

        if not isinstance(metadata_dict, dict):
            report["schema_errors"].append(f"{file_path}: frontmatter must be a YAML dictionary")
            continue

        # Validate with Pydantic
        try:
            metadata = HelpArticleMetadata.parse_obj(metadata_dict)
        except Exception as e:
            report["schema_errors"].append(f"{file_path}: schema validation error: {e}")
            continue

        if metadata.id != article_id:
            report["schema_errors"].append(f"{file_path}: metadata.id '{metadata.id}' != filename '{article_id}'")

        if metadata.locale != locale:
            report["schema_errors"].append(f"{file_path}: metadata.locale '{metadata.locale}' != dir locale '{locale}'")

        # Check headings
        headings = [line[3:].strip() for line in body.splitlines() if line.startswith("## ")]
        if headings != REQUIRED_HEADINGS:
            report["heading_errors"].append(
                f"{file_path}: headings {headings} != expected {REQUIRED_HEADINGS}"
            )

        # Check word count
        words = body.split()
        word_count = len(words)
        report["word_counts"][locale].append(word_count)
        if not 150 <= word_count <= 350:
            report["word_count_errors"].append(
                f"{file_path}: body has {word_count} words (must be 150-350)"
            )

        # Check actions
        for action_id in metadata.actions:
            if action_id not in ACTION_REGISTRY:
                report["action_errors"].append(
                    f"{file_path}: unknown action '{action_id}'"
                )

        articles_data[locale][article_id] = {
            "metadata": metadata,
            "path": file_path,
            "word_count": word_count,
        }

    # Second pass: cross-reference validation for related_articles
    for locale in ("en", "de"):
        locale_ids = report["article_ids"][locale]
        for article_id, data in articles_data[locale].items():
            metadata = data["metadata"]
            for rel in metadata.related_articles:
                if rel not in locale_ids:
                    report["related_article_errors"].append(
                        f"{data['path']}: related article '{rel}' does not exist in '{locale}' catalog"
                    )

    # Check parity between EN and DE
    en_ids = report["article_ids"]["en"]
    de_ids = report["article_ids"]["de"]
    missing_in_de = en_ids - de_ids
    missing_in_en = de_ids - en_ids
    if missing_in_de:
        report["warnings"].append(f"Articles in EN but missing in DE: {sorted(missing_in_de)}")
    if missing_in_en:
        report["warnings"].append(f"Articles in DE but missing in EN: {sorted(missing_in_en)}")

    # Try full load with official loader
    try:
        loaded = load_help_articles(content_root)
        report["loader_success"] = True
        report["loader_en_loaded"] = len(loaded.get("en", {}))
        report["loader_de_loaded"] = len(loaded.get("de", {}))
    except HelpContentError as e:
        report["loader_success"] = False
        report["loader_error"] = str(e)
    except Exception as e:
        report["loader_success"] = False
        report["loader_error"] = f"Unexpected error: {e}"

    return report


def print_report(report: dict[str, Any]) -> bool:
    print("=" * 70)
    print(f"GEOlyse Product Help QA Audit: {report['content_root']}")
    print("=" * 70)
    print(f"Total articles found: {report['total_files']} (Expected: {EXPECTED_TOPIC_COUNT * 2})")
    print(f"  - EN articles: {report['en_count']} (Expected: {EXPECTED_TOPIC_COUNT})")
    print(f"  - DE articles: {report['de_count']} (Expected: {EXPECTED_TOPIC_COUNT})")
    print("-" * 70)
    print("Domain distribution:")
    for d in DOMAINS:
        en_c = report["domain_counts"]["en"].get(d, 0)
        de_c = report["domain_counts"]["de"].get(d, 0)
        print(f"  - {d:18s}: EN={en_c:2d}, DE={de_c:2d}")
    print("-" * 70)

    if report["word_counts"]["en"]:
        avg_en = sum(report["word_counts"]["en"]) / len(report["word_counts"]["en"])
        min_en = min(report["word_counts"]["en"])
        max_en = max(report["word_counts"]["en"])
        print(f"EN word count stats: min={min_en}, max={max_en}, avg={avg_en:.1f}")
    if report["word_counts"]["de"]:
        avg_de = sum(report["word_counts"]["de"]) / len(report["word_counts"]["de"])
        min_de = min(report["word_counts"]["de"])
        max_de = max(report["word_counts"]["de"])
        print(f"DE word count stats: min={min_de}, max={max_de}, avg={avg_de:.1f}")

    print("-" * 70)
    print("Audit Checklist Results:")
    print(f"  - Schema errors:           {len(report['schema_errors'])}")
    print(f"  - Heading errors:          {len(report['heading_errors'])}")
    print(f"  - Word count errors:       {len(report['word_count_errors'])}")
    print(f"  - Unknown action errors:   {len(report['action_errors'])}")
    print(f"  - Broken related articles: {len(report['related_article_errors'])}")
    print(f"  - Loader success:          {report.get('loader_success', False)}")

    all_ok = True

    if report["en_count"] != EXPECTED_TOPIC_COUNT:
        print(f"\n[FAIL] EN count is {report['en_count']}, expected {EXPECTED_TOPIC_COUNT}")
        all_ok = False

    if report["de_count"] != EXPECTED_TOPIC_COUNT:
        print(f"\n[FAIL] DE count is {report['de_count']}, expected {EXPECTED_TOPIC_COUNT}")
        all_ok = False

    for category, errs in [
        ("Schema Errors", report["schema_errors"]),
        ("Heading Errors", report["heading_errors"]),
        ("Word Count Errors", report["word_count_errors"]),
        ("Action Errors", report["action_errors"]),
        ("Related Article Errors", report["related_article_errors"]),
        ("General Errors", report["errors"]),
    ]:
        if errs:
            all_ok = False
            print(f"\n[FAIL] {category} ({len(errs)}):")
            for err in errs[:15]:
                print(f"  - {err}")
            if len(errs) > 15:
                print(f"  ... and {len(errs) - 15} more")

    if not report.get("loader_success", False):
        all_ok = False
        print(f"\n[FAIL] packages.core.product_help.loader.load_help_articles failed:")
        print(f"  {report.get('loader_error')}")

    if all_ok:
        print("\n[SUCCESS] 100% PASS! All 364 articles meet all schema, content, and cross-reference constraints.")
    else:
        print("\n[FAILURE] Catalog does not meet 100% pass criteria.")

    print("=" * 70)
    return all_ok


def main() -> int:
    target_dir = Path("product-help/content")
    if len(sys.argv) > 1:
        target_dir = Path(sys.argv[1])

    report = audit_catalog(target_dir)
    success = print_report(report)
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
