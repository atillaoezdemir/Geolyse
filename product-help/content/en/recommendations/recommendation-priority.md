---
id: recommendation-priority
version: 1
title: Understanding Recommendation Priority Levels
locale: en
visibility: authenticated
contexts:
  - recommendations
  - tasks
  - projects
intents:
  - recommendation priority levels
  - what to fix first
  - high medium low priority
  - triage recommendations
keywords:
  - priority
  - high priority
  - medium priority
  - low priority
  - triage
  - impact
suggested_prompts:
  - "How does GEOlyse determine recommendation priority?"
  - "What makes an issue High Priority?"
  - "Should I fix all High Priority items before Medium ones?"
actions:
  - open_recommendations
related_articles:
  - recommendations-overview
  - mark-task-done
  - low-score
last_reviewed: 2026-09-05
---

## Short answer

GEOlyse categorizes recommendations into High, Medium, and Low priorities based on their direct weighting in your 0–100 GEO Score and their potential to block or enable generative search engine citations.

## Steps

1. Navigate to the **Recommendations panel** within your project.
2. Observe the priority badges beside each task: red for **High**, amber for **Medium**, and blue for **Low**.
3. Filter by **High Priority** to triage critical barriers, such as unindexed text layers in PDFs, missing application deadlines, or absent attribution signals.
4. Work through **Medium Priority** tasks to improve section readability, add descriptive subheadings, and expand module course summaries.
5. Schedule **Low Priority** items for routine maintenance, including secondary schema enrichment and minor styling consistency fixes.

## What happens next?

Focusing on High Priority items rapidly resolves the severe scoring penalties that hold projects in the "Needs Attention" band, delivering maximum return on editorial effort.

## Important notes

- High Priority issues generally represent fundamental extractability or verifiability failures that prevent AI engines from quoting your content.
- Medium and Low items still contribute to institutional authority and should be addressed systematically over time.
- Priorities are computed deterministically during Stage 5 (Synthesis) based on criterion weights and page importance metrics.
