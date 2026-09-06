---
id: reanalyze-after-fix
version: 1
title: Verifying Optimizations with Re-Analysis
locale: en
visibility: authenticated
contexts:
  - recommendations
  - tasks
  - projects
intents:
  - reanalyze after fix
  - verify recommendations
  - update score after editing website
  - recalculate score pipeline
keywords:
  - re-analysis
  - verification
  - pipeline run
  - score recalculation
  - single page analysis
  - confirm fixes
suggested_prompts:
  - "Why do I need to re-analyze after fixing recommendations?"
  - "How do I verify that my content updates improved my score?"
  - "Should I run a single-page analysis or a full project re-run?"
actions:
  - open_recommendations
  - start_analysis
related_articles:
  - mark-task-done
  - score-update-timing
  - score-change
last_reviewed: 2026-09-05
---

## Short answer

Re-analysis is required after deploying content fixes because GEOlyse evaluates live crawled content; your GEO Score and recommendation statuses update only when the pipeline re-fetches and re-evaluates the modified pages.

## Steps

1. Complete and publish all planned content, structural, or metadata updates on your live public website.
2. For isolated updates to a single URL, click **Re-analyze Page** in the page header of that URL's recommendation accordion.
3. For comprehensive or site-wide updates, navigate to the project header and click **Start Analysis**.
4. Confirm that the pipeline initiates and advances through the extraction, scoring, and synthesis stages.
5. Once the run completes, inspect the **GEO Score tab** to review the score improvement and verify that addressed tasks are archived.

## What happens next?

The pipeline evaluates fresh content snapshots against the six canonical criteria, automatically confirms verified fixes, archives resolved tasks, and updates your composite score.

## Important notes

- Changes made in your CMS or web server have zero impact on GEOlyse metrics until a pipeline run crawls and scores them.
- Single-page re-analysis provides rapid verification in 1–2 minutes, while full project analyses update sitewide aggregates and peer benchmarks.
- If an analysis discovers that a reported issue remains unaddressed, the recommendation remains open or will be re-flagged.
