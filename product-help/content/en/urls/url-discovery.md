---
id: url-discovery
version: 1
title: Automated URL Discovery
locale: en
visibility: authenticated
contexts:
  - urls
  - analysis
intents:
  - automated url discovery
  - how link discovery works
  - internal link extraction
  - discovery pipeline stage
keywords:
  - url discovery
  - link extraction
  - discovery stage
  - internal links
  - crawler traversal
  - seed urls
suggested_prompts:
  - "How does GEOlyse discover new pages across my website?"
  - "What happens during the URL discovery stage of an analysis?"
actions:
  - open_project_settings
  - open_project_overview
related_articles:
  - crawl-depth
  - sitemaps
last_reviewed: 2026-09-05
---

## Short answer

Automated URL discovery identifies target pages by combining XML sitemaps, manually specified URLs, and recursive HTML hyperlink extraction up to your configured crawl depth.

## Steps

1. The discovery stage begins using the project root URL, sitemaps, and manual URLs as starting seeds.
2. As seed pages are downloaded, internal hyperlinks (`<a href="...">`) are parsed and normalized.
3. Extracted URLs are validated against allowed hostnames, robots.txt, and path prefix rules.
4. Valid URLs within depth limits are appended to the pending extraction queue.
5. Discovery concludes when reachable paths have been cataloged or the Maximum URLs cap is reached.

## What happens next?

Discovered URLs advance into the content extraction and PDF processing stages, where raw HTML and document text are ingested for AI evaluation across the six canonical criteria.

## Important notes

- Orphan pages not linked in navigation menus and omitted from sitemaps will not be discovered automatically; add them manually in Project Settings.
- Discovery logs can be inspected under Run Detail to identify any skipped or invalid links.
- Discovery never modifies or deletes project configurations or prior audit data.
