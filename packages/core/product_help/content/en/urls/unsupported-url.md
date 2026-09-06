---
id: unsupported-url
version: 1
title: Handling Unsupported URLs
locale: en
visibility: authenticated
contexts:
  - urls
  - projects
intents:
  - unsupported url schemes
  - invalid url types in crawl
  - why was url skipped
  - non web protocol handling
keywords:
  - unsupported url
  - protocol schemes
  - mailto
  - tel
  - javascript links
  - skipped urls
suggested_prompts:
  - "Why does GEOlyse ignore mailto: and tel: links?"
  - "What URL formats are unsupported by the crawler?"
actions:
  - open_create_project
  - open_project_settings
related_articles:
  - url-validation
  - blocked-or-private-url
last_reviewed: 2026-09-05
---

## Short answer

GEOlyse audits public HTTP and HTTPS web pages and PDF documents; non-web protocol schemes, client scripts, and unsupported media files are skipped during crawling.

## Steps

1. Inspect the discovery logs under **Run Detail** or review the URL Scope table in Project Settings.
2. Identify links tagged as unsupported, such as `mailto:`, `tel:`, or `javascript:void(0)`.
3. Check for unsupported binary media files such as video streams (`.mp4`), zip archives, or executable binaries.
4. Ensure critical content is published as accessible HTML pages or readable PDF files.
5. Re-run your analysis once link structures and file formats are verified.

## What happens next?

Unsupported protocols and binary files are filtered out during link normalization and do not consume crawl quota or AI evaluation tokens.

## Important notes

- Contact links like `mailto:` and phone numbers are still parsed as text signals for Authority and Citation criteria evaluations, though not crawled as pages.
- Anchor links pointing to internal page fragments (e.g., `#contact`) are normalized to their base URL.
- Unsupported URLs never trigger pipeline run failures; they are safely bypassed.
