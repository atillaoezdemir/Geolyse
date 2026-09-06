---
id: crawl-limits
version: 1
title: Managing Crawl Limits
locale: en
visibility: authenticated
contexts:
  - urls
  - projects
intents:
  - manage crawl limits
  - set maximum urls per run
  - configure page cap
  - adjust crawler budget
keywords:
  - crawl limits
  - max urls
  - page cap
  - crawler budget
  - crawl quota
  - pipeline limits
suggested_prompts:
  - "What is the maximum number of URLs GEOlyse can crawl in one run?"
  - "How do I adjust the page limit for a project audit?"
actions:
  - open_project_settings
related_articles:
  - crawl-depth
  - project-settings
last_reviewed: 2026-09-05
---

## Short answer

Crawl limits establish boundaries on the maximum number of web pages and PDF documents GEOlyse will fetch and analyze during a single pipeline run.

## Steps

1. Open Project Settings and navigate to the **Crawl Parameters** section.
2. Locate the **Maximum URLs per Run** input field.
3. Enter your desired URL limit (e.g., 50 for quick audits or 500 for comprehensive institutional reviews).
4. Optionally configure maximum thresholds for linked PDF documents and extraction timeouts.
5. Review the balance between crawl depth and overall URL quota before saving.
6. Click **Save Changes** to apply the updated limit for future runs.

## What happens next?

When an audit run reaches the specified URL threshold, discovery completes gracefully. Candidate URLs exceeding the limit remain queued in the database for subsequent analysis runs.

## Important notes

- Lower crawl limits yield faster audit completion times and reduce AI token consumption.
- Higher limits provide broader coverage across the six canonical criteria for large websites.
- Changing crawl limits does not delete any past audit records, reports, or project configurations.
