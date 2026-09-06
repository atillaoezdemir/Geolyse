from __future__ import annotations

from pathlib import Path
from typing import Any
import yaml

from packages.core.product_help.actions import ACTION_REGISTRY
from packages.core.product_help.schemas import HelpArticleMetadata

REQUIRED_HEADINGS = ["Short answer", "Steps", "What happens next?", "Important notes"]


def quote_yaml(s: str) -> str:
    if any(c in s for c in [":", '"', "'", "?", "#", "{", "}", "[", "]", "&", "*", "!", "|", ">", "%", "@", "`"]):
        return yaml.safe_dump(s, default_style='"', allow_unicode=True).strip()
    return s


def format_frontmatter(metadata: dict[str, Any]) -> str:
    # Validate with Pydantic first
    validated = HelpArticleMetadata.parse_obj(metadata)
    
    # Custom format to ensure clean yaml indentation and field order
    lines = ["---"]
    lines.append(f"id: {validated.id}")
    lines.append(f"version: {validated.version}")
    lines.append(f"title: {quote_yaml(validated.title)}")
    lines.append(f"locale: {validated.locale}")
    lines.append(f"visibility: {validated.visibility.value}")
    
    lines.append("contexts:")
    for ctx in validated.contexts:
        lines.append(f"  - {ctx}")
        
    lines.append("intents:")
    for it in validated.intents:
        lines.append(f"  - {quote_yaml(it)}")
        
    lines.append("keywords:")
    for kw in validated.keywords:
        lines.append(f"  - {quote_yaml(kw)}")
        
    lines.append("suggested_prompts:")
    for sp in validated.suggested_prompts:
        lines.append(f"  - {quote_yaml(sp)}")
        
    if validated.actions:
        lines.append("actions:")
        for act in validated.actions:
            lines.append(f"  - {act}")
    else:
        lines.append("actions: []")
        
    lines.append("related_articles:")
    for ra in validated.related_articles:
        lines.append(f"  - {ra}")
        
    lines.append(f"last_reviewed: {validated.last_reviewed.isoformat()}")
    lines.append("---")
    return "\n".join(lines)


def make_article(
    category: str | None = None,
    metadata: dict[str, Any] | None = None,
    body: str | None = None,
    base_dir: Path | str = "product-help/content",
    output_root: Path | str | None = None,
    # Direct keyword args:
    id: str | None = None,
    locale: str | None = None,
    title: str | None = None,
    version: int = 1,
    visibility: str = "authenticated",
    contexts: list[str] | None = None,
    intents: list[str] | None = None,
    keywords: list[str] | None = None,
    suggested_prompts: list[str] | None = None,
    actions: list[str] | None = None,
    related_articles: list[str] | None = None,
    last_reviewed: str = "2026-09-05",
    short_answer: str | None = None,
    steps: list[str] | None = None,
    what_happens_next: str | None = None,
    important_notes: list[str] | None = None,
    **kwargs: Any,
) -> Path:
    if output_root is not None:
        base_dir = output_root

    if metadata is None and id is not None:
        metadata = {
            "id": id,
            "version": version,
            "title": title,
            "locale": locale,
            "visibility": visibility,
            "contexts": contexts or ["global"],
            "intents": intents or [],
            "keywords": keywords or [],
            "suggested_prompts": suggested_prompts or [],
            "actions": actions or [],
            "related_articles": related_articles or [],
            "last_reviewed": last_reviewed,
        }

    if body is None and short_answer is not None:
        steps_lines = "\n".join(f"{i+1}. {s}" for i, s in enumerate(steps or []))
        notes_lines = "\n".join(f"- {n}" for n in (important_notes or []))
        body = f"""## Short answer

{short_answer.strip()}

## Steps

{steps_lines.strip()}

## What happens next?

{what_happens_next.strip() if what_happens_next else ""}

## Important notes

{notes_lines.strip()}"""

    if metadata is None or body is None:
        raise ValueError("make_article requires either metadata+body or id+locale+short_answer+steps...")

    base_path = Path(base_dir)
    locale_val = metadata["locale"]
    article_id = metadata["id"]
    category_val = category or "general"
    
    # Check actions
    for action in metadata.get("actions", []):
        if action not in ACTION_REGISTRY:
            raise ValueError(f"Unknown action {action} in article {article_id}")
            
    # Check headings
    body_clean = body.strip()
    headings = [line[3:].strip() for line in body_clean.splitlines() if line.startswith("## ")]
    if headings != REQUIRED_HEADINGS:
        raise ValueError(f"Article {article_id} has invalid headings: {headings} (expected {REQUIRED_HEADINGS})")
        
    # Check word count
    words = body_clean.split()
    word_count = len(words)
    if not (150 <= word_count <= 350):
        raise ValueError(f"Article {article_id} ({locale_val}) word count {word_count} is outside [150, 350]")
        
    frontmatter = format_frontmatter(metadata)
    full_content = f"{frontmatter}\n\n{body_clean}\n"
    
    target_dir = base_path / locale_val / category_val
    target_dir.mkdir(parents=True, exist_ok=True)
    target_file = target_dir / f"{article_id}.md"
    
    target_file.write_text(full_content, encoding="utf-8")
    print(f"Generated {target_file} ({word_count} words)")
    return target_file


def validate_catalog(
    base_dir: Path | str = "product-help/content",
    categories: list[str] | None = None,
) -> dict[str, int]:
    base_path = Path(base_dir)
    articles_by_locale: dict[str, dict[str, Any]] = {}
    
    for path in sorted(base_path.glob("*/*/*.md")):
        cat = path.parent.name
        if categories and cat not in categories:
            continue
        raw = path.read_text(encoding="utf-8")
        if not raw.startswith("---\n"):
            raise ValueError(f"{path}: missing frontmatter start")
        parts = raw[4:].split("\n---\n", 1)
        if len(parts) != 2:
            raise ValueError(f"{path}: unclosed frontmatter")
        meta_raw, body = parts
        meta = yaml.safe_load(meta_raw)
        validated_meta = HelpArticleMetadata.parse_obj(meta)
        
        locale = validated_meta.locale
        article_id = validated_meta.id
        if article_id != path.stem:
            raise ValueError(f"{path}: id mismatch {article_id} vs {path.stem}")
            
        headings = [line[3:].strip() for line in body.strip().splitlines() if line.startswith("## ")]
        if headings != REQUIRED_HEADINGS:
            raise ValueError(f"{path}: invalid headings {headings}")
            
        wc = len(body.strip().split())
        if not (150 <= wc <= 350):
            raise ValueError(f"{path}: word count {wc} out of range [150, 350]")
            
        articles_by_locale.setdefault(locale, {})[article_id] = {
            "metadata": validated_meta,
            "path": path,
            "wc": wc,
        }
        
    # Check related articles
    for locale, articles in articles_by_locale.items():
        for art_id, item in articles.items():
            meta = item["metadata"]
            for action in meta.actions:
                if action not in ACTION_REGISTRY:
                    raise ValueError(f"{item['path']}: action {action} not in ACTION_REGISTRY")
            for rel in meta.related_articles:
                if rel not in articles:
                    raise ValueError(f"{item['path']}: related article '{rel}' not found in locale '{locale}'")
                    
    counts = {loc: len(arts) for loc, arts in articles_by_locale.items()}
    print(f"Validation successful! Counts per locale: {counts}")
    return counts
