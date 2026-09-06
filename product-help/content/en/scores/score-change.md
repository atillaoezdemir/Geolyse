---
id: score-change
version: 1
title: Understanding Why GEO Scores Change
locale: en
visibility: authenticated
contexts:
  - scores
  - projects
intents:
  - why did my score change
  - score dropped after analysis
  - score fluctuation reasons
  - compare score runs
keywords:
  - score change
  - score drop
  - fluctuation
  - re-analysis
  - crawl expansion
  - content updates
suggested_prompts:
  - "Why did my GEO Score change after the last run?"
  - "What caused my score to drop unexpectedly?"
  - "How do new crawled URLs affect my overall score?"
actions:
  - open_geo_score
  - open_history
related_articles:
  - score-history
  - score-update-timing
  - reanalyze-after-fix
last_reviewed: 2026-09-05
---

## Short answer

GEO Score changes between analysis runs reflect modifications to your website content, alterations in crawl scope (such as discovering low-quality subpages), or the successful implementation of high-priority recommendations.

## Steps

1. Open your project dashboard and select the **GEO Score tab**.
2. Click on the **Score History** card to view the score delta between the latest run and earlier analyses.
3. Navigate to **Analysis History** to compare the number of crawled URLs and PDFs between consecutive runs.
4. Check whether newly included URL paths introduced thin pages, placeholder templates, or unformatted PDF files.
5. Review the **Recommendations panel** to confirm whether previously resolved tasks were verified or reopened.

## What happens next?

Analyzing score deltas allows you to verify that content enhancements achieved the intended score improvement and helps diagnose when newly crawled pages dilute your aggregate score.

## Important notes

- Expanding crawl limits can temporarily lower your overall score if the crawler discovers unoptimized archives or administrative notices.
- Content updates that remove dates, statistics, or faculty names can trigger an immediate drop in Evidence and Authority scores.
- Unfinished or aborted pipeline runs do not update the score or affect the historical trend graph.
