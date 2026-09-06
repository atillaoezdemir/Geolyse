---
id: low-score
version: 1
title: Diagnosing and Resolving a Low GEO Score
locale: en
visibility: authenticated
contexts:
  - scores
  - projects
intents:
  - fix low geo score
  - why is my score low
  - improve poor score
  - low score troubleshooting
keywords:
  - low score
  - score improvement
  - canonical criteria
  - recommendations
  - coverage gaps
  - missing evidence
suggested_prompts:
  - "Why is my project GEO Score below 50?"
  - "Which criteria should I remediate first to raise my score?"
  - "How do I prioritize fixes for a low score?"
actions:
  - open_recommendations
  - open_geo_score
related_articles:
  - understand-geo-score
  - recommendations-overview
  - recommendation-priority
last_reviewed: 2026-09-05
---

## Short answer

A low GEO Score (typically below 50 out of 100) indicates significant deficiencies across one or more canonical criteria—most commonly inadequate query coverage, missing factual evidence, unreadable PDF documents, or absent citation markup.

## Steps

1. Open the **GEO Score tab** to identify which of the six canonical criteria scored lowest.
2. Check **Coverage** and **Evidence** first; weak scores here indicate thin content, missing admissions data, or unbacked claims.
3. Check **Clarity** to detect unextractable scanned PDFs or broken heading hierarchies that prevent machine comprehension.
4. Navigate to the **Recommendations panel** and apply the **High Priority** filter to review critical remediation tasks.
5. Implement the recommended text and metadata updates in your content management system.
6. Trigger a re-analysis from the project header once updates are live on your website.

## What happens next?

The pipeline re-evaluates the updated assets against all six canonical criteria, recalculates the composite score, and archives resolved recommendations from the active queue.

## Important notes

- Deficits in Coverage and Evidence typically cause the sharpest score drops because AI search engines prioritize direct, factual answers.
- Uploading scanned PDFs without an OCR text layer severely degrades both Clarity and Citation scores across the entire project.
- Score changes appear only after a new analysis pipeline completes; manual edits require a re-analysis run to take effect.
