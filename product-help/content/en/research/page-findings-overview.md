---
id: page-findings-overview
version: 1
title: Page Findings Overview
locale: en
visibility: authenticated
contexts:
- projects
- research
intents:
- view crawled pages
- check page audit scores
- filter project web pages
- inspect page findings table
keywords:
- page findings
- crawled urls
- page scores
- http status
- word count
- audit table
suggested_prompts:
- Where can I see the list of all audited pages?
- How do I sort pages by GEO score in Research?
actions:
- open_research
related_articles:
- page-detail
- page-audit-signals
- page-score
last_reviewed: '2026-09-05'
---

## Short answer

The Page Findings overview provides a comprehensive tabular inventory of all HTML web pages discovered, crawled, and analyzed during the audit, displaying HTTP status codes, word counts, content types, and individual GEO scores.

## Steps

1. Navigate to the Research screen of your active project from the main menu.
2. Select the Page Findings tab to display the full inventory table of audited web pages.
3. Enter path segments or keywords in the search bar to locate specific URLs or university department sections.
4. Sort the table by clicking column headers such as GEO Score, Word Count, or HTTP Status.
5. Click on any row to drill down into the deep Page Detail inspection drawer.

## What happens next?

Selecting a page row opens the granular Page Detail view where you can inspect canonical evaluation scores, machine-readability signals, factual evidence quotes, and discovered PDF attachments linked from that page.

## Important notes

- Only successfully fetched HTML pages with valid content appear in this table; excluded URLs remain in URL Scope.
- Pages returning HTTP 404 or 500 errors are flagged with error badges to highlight broken internal links.
- High-priority academic landing pages (degree curricula, admission guidelines) should be prioritized for review.
