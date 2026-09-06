---
id: benchmark-member-limits
version: 1
title: Member URL and Depth Limits in Benchmarks
locale: en
visibility: authenticated
contexts:
  - benchmarks
intents:
  - set member crawl limits
  - configure max urls in benchmark
  - benchmark member depth limit
  - adjust pdf limits per member
keywords:
  - member limits
  - max urls
  - max depth
  - max pdfs
  - crawl constraints
  - balanced audit
suggested_prompts:
  - "How do member URL limits ensure fair benchmark comparisons?"
  - "Where do I configure max depth and max URLs for a benchmark member?"
actions:
  - open_benchmarks
related_articles:
  - benchmark-member-settings
  - benchmark-member-crawl-scope
  - trigger-benchmark-analysis
last_reviewed: 2026-09-05
---

## Short answer

Member limits establish maximum thresholds for URLs, crawl depth, and linked PDFs for each institution in a benchmark. Setting uniform limits ensures balanced sample sizes and prevents one massive website from dominating comparative metrics.

## Steps

1. Open Cluster Settings within your benchmark cluster.
2. Click Edit Member Config next to the institution you want to configure.
3. Set Max URLs (e.g., 25 or 50 pages) to cap the number of audited pages.
4. Set Max Depth (e.g., 3 levels) to constrain crawler traversal distance from the starting URL.
5. Set Max PDFs (e.g., 5 documents) to control module handbook and curriculum PDF evaluations.
6. Click Save Configuration.

## What happens next?

During cluster audits, the crawler halts once the member's configured ceiling is reached, producing comparable, statistically balanced samples across all competing institutions.

## Important notes

- Preset templates default to 25 URLs, depth 3, and 5 PDFs per member for fast, reliable comparisons.
- Balanced limits prevent larger university domains with thousands of sub-pages from distorting overall score averages.
- Member limits apply only to runs triggered from this benchmark cluster.
