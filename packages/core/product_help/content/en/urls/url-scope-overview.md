---
id: url-scope-overview
version: 1
title: URL Scope Overview
locale: en
visibility: authenticated
contexts:
  - urls
  - projects
intents:
  - url scope overview
  - how crawl scope works
  - manage project urls
  - url inclusion and exclusion rules
keywords:
  - url scope
  - crawl scope
  - discovered urls
  - included urls
  - excluded urls
  - url management
suggested_prompts:
  - "How does URL scoping work in GEOlyse?"
  - "What is the difference between discovered, included, and excluded URLs?"
actions:
  - open_project_settings
  - open_project_overview
related_articles:
  - add-url-to-project-scope
  - url-discovery
last_reviewed: 2026-09-05
---

## Short answer

URL Scope defines the exact boundaries of web pages and PDF documents evaluated by GEOlyse, dividing addresses into discovered, manually included, and excluded categories.

## Steps

1. Open your project and select the **Settings** tab, then navigate to **Crawl Scope**.
2. Review the **Discovered URLs** table populated through sitemap parsing and link discovery.
3. Check the **Included URLs** list to see paths explicitly targeted for comprehensive analysis.
4. Inspect the **Excluded URLs** list to see pages deliberately bypassed during crawls.
5. Add prefix rules or adjust limits to refine the crawl boundaries before the next audit.

## What happens next?

During the next pipeline run, the discovery worker checks discovered hyperlinks against your inclusion and exclusion rules, fetching only approved pages for content and PDF analysis.

## Important notes

- Excluding URLs from the crawl scope never deletes the project or its existing audit records.
- URLs outside configured allowed hostnames are automatically ignored during discovery.
- Refining your URL scope focuses LLM evaluation tokens on the most strategic content pages.
