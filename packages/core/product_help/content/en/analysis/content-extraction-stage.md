---
id: content-extraction-stage
version: 1
title: "Stage 2: HTML Content Extraction and Sanitization"
locale: en
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - how html is extracted
  - content extraction stage
  - html content cleaning
  - text extraction process
keywords:
  - extraction
  - html
  - dom cleaning
  - worker flow
  - sanitization
  - text extraction
  - snapshots
suggested_prompts:
  - "How does the content extraction stage process HTML?"
  - "What data is collected during page extraction?"
actions:
  - open_history
  - open_project_overview
related_articles:
  - discovery-stage
  - pdf-processing-stage
  - llm-evaluation-stage
last_reviewed: 2026-09-05
---

## Short answer

Stage 2 (Content Extraction) downloads HTML pages discovered in Stage 1, cleans away boilerplate navigation and styling, and generates structured text snapshots for evaluation.

## Steps

1. Launch an analysis run and monitor the progress in Analysis History.
2. In the Run detail view, observe the transition from Discovery to Content Extraction.
3. Monitor the extraction progress bar showing successfully fetched HTML documents and response codes.
4. Check for any HTTP error flags, redirects, or unreachable resources reported by workers.
5. Review the extracted textual representation of sample pages in the project research view.

## What happens next?

Asynchronous crawler workers fetch the raw HTML response for each included project URL. The extraction pipeline strips boilerplate headers, footers, navigation menus, inline scripts, and advertising frames using structural DOM cleaning heuristics. The remaining primary body content is converted into normalized markdown text. GEOlyse calculates a cryptographic content hash for each page snapshot to detect modifications over time. Extracted internal anchor links, external citations, and embedded PDF references are cataloged into relational tables for downstream processing.

## Important notes

- Pages returning 4xx or 5xx HTTP response codes are logged as crawl anomalies and excluded from LLM evaluation.
- Dynamic single-page applications requiring heavy JavaScript rendering may need dedicated pre-rendering if content is not present in initial HTML.
- Content extraction strictly adheres to server-side rate limits and crawl delay directives to prevent overloading host infrastructure.
- Raw HTML snapshots are stored securely to allow differential auditing across future pipeline runs.
