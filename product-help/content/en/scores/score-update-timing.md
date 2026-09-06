---
id: score-update-timing
version: 1
title: When and How GEO Scores Update
locale: en
visibility: authenticated
contexts:
  - scores
  - projects
intents:
  - when do scores update
  - why did score not change immediately
  - score update timing
  - pipeline completion score
keywords:
  - update timing
  - synthesis stage
  - pipeline completion
  - recalculation
  - re-analysis
  - fresh metrics
suggested_prompts:
  - "Why hasn't my score updated after editing my website?"
  - "At what stage of the pipeline are scores calculated?"
  - "How long does it take for a score update to appear?"
actions:
  - open_history
  - start_analysis
related_articles:
  - score-change
  - score-history
  - reanalyze-after-fix
last_reviewed: 2026-09-05
---

## Short answer

GEO Scores do not update in real time when you edit your external website; scores update exclusively upon the successful completion of Stage 5 (Synthesis Stage) of a GEOlyse analysis pipeline run.

## Steps

1. Make and publish your content, formatting, or metadata changes on your public website or CMS.
2. Open your GEOlyse project dashboard and verify that no other analysis run is currently active.
3. Click **Start Analysis** in the project header or trigger a targeted page analysis from the Recommendations tab.
4. Monitor pipeline execution through its five sequential stages: Discovery, Extraction, PDF Processing, LLM Evaluation, and Synthesis.
5. Refresh the **GEO Score tab** once the pipeline status transitions to Completed.

## What happens next?

During Stage 5, the synthesis worker aggregates individual page scores, weights asset contributions, recalculates criteria ratings, and writes fresh metrics to the database.

## Important notes

- Edits in your external CMS or web server have zero impact on GEOlyse dashboards until a crawler re-fetches and evaluates the pages.
- If a pipeline run fails or is cancelled before Stage 5 finishes, the previous score remains active and unaffected.
- Full project runs take between 5 and 25 minutes depending on crawl limits, document count, and OCR requirements.
