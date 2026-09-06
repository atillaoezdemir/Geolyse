---
id: synthesis-stage
version: 1
title: "Stage 5: Score Aggregation and Recommendation Synthesis"
locale: en
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - how scores are synthesized
  - recommendation synthesis stage
  - score aggregation process
  - final pipeline stage
keywords:
  - synthesis
  - aggregation
  - recommendations
  - geo score
  - content gaps
  - prioritization
  - final stage
suggested_prompts:
  - "What happens during the synthesis stage?"
  - "How are overall GEO scores and recommendations compiled?"
actions:
  - open_geo_score
  - open_recommendations
  - open_history
related_articles:
  - llm-evaluation-stage
  - run-detail
  - analysis-stages
last_reviewed: 2026-09-05
---

## Short answer

Stage 5 (Synthesis) aggregates individual page and PDF evaluation scores into project-level GEO scores, detects cross-cutting content gaps, and prioritizes actionable recommendations.

## Steps

1. Monitor your active pipeline run in the Analysis History screen.
2. Watch as Stage 5 (Synthesis) begins following the completion of LLM evaluation.
3. Review the aggregation tasks as they calculate weighted dimensional scores and overall ratings.
4. Wait for the pipeline status badge to transition from Running to Completed.
5. Navigate to the Project Overview and Recommendations tabs to explore synthesized results.

## What happens next?

The synthesis engine pulls all page-level and document-level scoring records generated during Stage 4. It computes weighted project-level scores for each of the six canonical criteria, derives the overall GEO score, and calculates historical trend deltas compared to preceding runs. In parallel, recommendation synthesis algorithms group redundant findings, identify high-impact content deficiencies, rank suggested tasks by urgency and effort, and generate a formal comparison summary. Finally, the pipeline marks the run completed and unlocks the project concurrency mutex.

## Important notes

- Synthesis is computationally lightweight but requires successful evaluation data from upstream stages.
- If no URLs were successfully scored during Stage 4, synthesis marks the run with empty findings.
- Generated recommendations automatically link to specific URLs and extracted excerpts for clear remediation.
- Synthesis results become the authoritative active dataset for project dashboards and exportable reports.
