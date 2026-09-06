from __future__ import annotations

import sys
from pathlib import Path
import yaml

repo_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(repo_root))

from packages.core.product_help.actions import ACTION_REGISTRY
from packages.core.product_help.schemas import HelpArticleMetadata
from packages.core.product_help.loader import REQUIRED_HEADINGS

EXPECTED_TOPICS = [
    ("general", "welcome"),
    ("general", "product-overview"),
    ("general", "platform-navigation"),
    ("general", "dashboard-overview"),
    ("general", "dashboard-customization"),
    ("general", "glossary"),
    ("general", "geo-and-generative-engine-optimization"),
    ("general", "data-and-analysis-lifecycle"),
    ("general", "privacy-and-data-retention"),
    ("general", "supported-languages"),
    ("account", "signing-in"),
    ("account", "session-expired"),
    ("account", "account-profile"),
    ("account", "change-password"),
    ("account", "account-security"),
    ("account", "logout-and-session-revocation"),
    ("account", "admin-access"),
]

def validate() -> None:
    content_root = repo_root / "product-help" / "content"
    errors = []
    checked = 0

    articles_by_locale: dict[str, set[str]] = {"en": set(), "de": set()}

    # First pass: load and verify files exist and parse
    for category, topic_id in EXPECTED_TOPICS:
        for locale in ["en", "de"]:
            p = content_root / locale / category / f"{topic_id}.md"
            if not p.exists():
                errors.append(f"Missing file: {p}")
                continue
            articles_by_locale[locale].add(topic_id)

    # Second pass: validate content
    for category, topic_id in EXPECTED_TOPICS:
        for locale in ["en", "de"]:
            p = content_root / locale / category / f"{topic_id}.md"
            if not p.exists():
                continue

            raw = p.read_text(encoding="utf-8")
            if not raw.startswith("---\n"):
                errors.append(f"{p}: Missing frontmatter start")
                continue

            parts = raw[4:].split("\n---\n", 1)
            if len(parts) != 2:
                errors.append(f"{p}: Malformed frontmatter delimiter")
                continue

            meta_raw, body = parts
            meta_dict = yaml.safe_load(meta_raw)
            try:
                meta = HelpArticleMetadata.parse_obj(meta_dict)
            except Exception as e:
                errors.append(f"{p}: Metadata validation error: {e}")
                continue

            # Validate ID and locale
            if meta.id != topic_id:
                errors.append(f"{p}: ID mismatch ({meta.id} != {topic_id})")
            if meta.locale != locale:
                errors.append(f"{p}: Locale mismatch ({meta.locale} != {locale})")
            if meta.version != 1:
                errors.append(f"{p}: Version is not 1 ({meta.version})")
            if str(meta.last_reviewed) != "2026-09-05":
                errors.append(f"{p}: last_reviewed mismatch ({meta.last_reviewed})")

            # Validate actions
            for act in meta.actions:
                if act not in ACTION_REGISTRY:
                    errors.append(f"{p}: Action '{act}' not in ACTION_REGISTRY")

            # Validate related articles
            for rel in meta.related_articles:
                if rel not in articles_by_locale[locale]:
                    errors.append(f"{p}: Related article '{rel}' not found in locale '{locale}'")

            # Validate headings
            body_clean = body.strip()
            headings = [line[3:].strip() for line in body_clean.splitlines() if line.startswith("## ")]
            if headings != REQUIRED_HEADINGS:
                errors.append(f"{p}: Headings {headings} != {REQUIRED_HEADINGS}")

            # Validate word count
            wc = len(body_clean.split())
            if not (150 <= wc <= 350):
                errors.append(f"{p}: Word count {wc} outside [150, 350]")

            # Check no raw URLs like /{locale}/...
            if "/{locale}/" in body_clean or "/projects/" in body_clean or "/dashboard" in body_clean:
                # check if raw URL route exists in body
                for word in body_clean.split():
                    if word.startswith("/en/") or word.startswith("/de/") or word.startswith("/{locale}/"):
                        errors.append(f"{p}: Raw route URL in prose: {word}")

            checked += 1
            print(f"OK: {p.relative_to(content_root)} ({wc} words, actions: {meta.actions}, related: {meta.related_articles})")

    if errors:
        print("\nERRORS FOUND:")
        for err in errors:
            print(f"  - {err}")
        sys.exit(1)
    else:
        print(f"\nAll {checked} files validated successfully with ZERO errors!")

if __name__ == "__main__":
    validate()
