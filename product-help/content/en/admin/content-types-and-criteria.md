---
id: content-types-and-criteria
version: 1
title: Mapping Content Types to Evaluation Criteria
locale: en
visibility: authenticated
contexts:
  - global
  - admin
intents:
  - map criteria to content
  - content types evaluation
  - configure scoring criteria
  - academic pdf criteria
keywords:
  - content types
  - criteria
  - html pages
  - academic pdfs
  - coverage
  - authority
suggested_prompts:
  - "How are criteria mapped to different content types?"
  - "Which criteria apply to academic PDFs versus web pages?"
actions:
  - open_ai_pipeline_admin
related_articles:
  - ai-pipeline-prompts
  - manual-page-evaluation
  - pdf-processing-failed
last_reviewed: 2026-09-05
---

## Short answer
GEOlyse evaluates both HTML web pages and academic PDF documents using the six canonical criteria: Coverage, Evidence, Coherence, Clarity, Authority, and Citation. This administrative view configures rubric mappings and criteria weightings specific to each document format.

## Steps
1. Navigate to AI Pipeline Admin and choose the Content Types & Criteria section.
2. Select the target document type: HTML Web Pages or Academic PDFs.
3. Review the active criteria matrix showing which evaluators run for that content type.
4. Inspect weight assignments for each criterion (for instance, emphasizing Citation and Authority for research publications).
5. Adjust threshold scores that trigger low-score recommendations in project reports.
6. Click Save Criteria Mapping to apply your adjustments.

## What happens next?
During stage 4 evaluation, documents are routed to rubrics configured for their specific content type. The resulting criteria scores (0 to 100) are aggregated into the overall GEO score according to these weights.

## Important notes
Web pages emphasize direct answer Coverage and structural Clarity, whereas academic PDFs receive deeper checks on institutional Authority and verifiable Citations. All criteria conform strictly to the canonical six-criteria standard across the platform.
