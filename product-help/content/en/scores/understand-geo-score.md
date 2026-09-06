---
id: understand-geo-score
version: 1
title: Understand How the GEO Score is Calculated
locale: en
visibility: authenticated
contexts:
  - scores
  - projects
intents:
  - how is geo score calculated
  - understand geo score calculation
  - what determines geo score
  - aggregate score formula
keywords:
  - calculation
  - canonical criteria
  - llm evaluation
  - synthesis
  - aggregation
  - page weighting
suggested_prompts:
  - "How does GEOlyse calculate the 0-100 score?"
  - "Which factors are combined into the composite score?"
  - "How do individual page scores affect the project rating?"
actions:
  - open_geo_score
  - open_project_overview
related_articles:
  - geo-score-overview
  - score-criteria
  - score-change
last_reviewed: 2026-09-05
---

## Short answer

The GEO Score is calculated by evaluating crawled web pages and PDF assets across six canonical criteria—Coverage, Evidence, Coherence, Clarity, Authority, and Citation—and aggregating these multi-stage LLM evaluations into a normalized 0–100 composite rating.

## Steps

1. Open your project dashboard and navigate to the **GEO Score tab**.
2. Inspect the **Criteria Contribution Matrix** to view individual scores for each of the six canonical dimensions.
3. Click into individual criteria cards to review page-level scores and underlying LLM reasoning excerpts.
4. Compare the sub-score distribution between HTML web pages and uploaded or linked PDF documents.
5. Check the synthesis summary to understand how individual chunk ratings aggregate into the site-wide composite score.

## What happens next?

Understanding how criteria combine enables you to target the lowest-scoring pillars first, producing rapid improvements in overall generative discoverability and citation frequency.

## Important notes

- The calculation uses deterministic aggregation algorithms applied to multi-criteria evaluations from Stage 4 (LLM Evaluation) of the pipeline.
- Page importance weighting applies to critical institutional pages, ensuring core landing pages carry appropriate weight in the aggregate total.
- The aggregate score updates exclusively upon the completion of Stage 5 (Synthesis Stage) of an analysis run.
