---
id: llm-evaluation-stage
version: 1
title: "Stage 4: Multi-Criteria LLM Evaluation"
locale: en
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - how llm evaluation works
  - ai evaluation stage
  - evaluating canonical criteria
  - llm scoring process
keywords:
  - llm evaluation
  - canonical criteria
  - coverage
  - evidence
  - authority
  - scoring
  - gemini
suggested_prompts:
  - "How does the LLM evaluate project pages and PDFs?"
  - "Which criteria are assessed during the LLM stage?"
actions:
  - open_history
  - open_geo_score
  - open_recommendations
related_articles:
  - analysis-stages
  - synthesis-stage
  - pdf-processing-stage
last_reviewed: 2026-09-05
---

## Short answer

Stage 4 (LLM Evaluation) submits cleaned text snapshots from HTML pages and PDFs to generative AI models to score your content against the six canonical GEO criteria.

## Steps

1. Start an analysis run and monitor the Analysis History screen.
2. Open the Run detail view to track execution as it enters Stage 4 (LLM Evaluation).
3. Observe the progress counter tracking scored pages and evaluated PDF documents.
4. Check for any rate limit retries or batch processing delays in the stage logs.
5. Review the resulting multi-criteria findings across individual pages in the Research view once finished.

## What happens next?

The scoring pipeline batches normalized content snapshots and constructs structured evaluation prompts for the underlying Gemini language model. Each page and PDF document is rigorously assessed across the six canonical criteria: Coverage, Evidence, Coherence, Clarity, Authority, and Citation. The model returns structured evaluation payloads containing criterion scores (0 to 100), qualitative rationale, detected factual citations, content gaps, and actionable recommendations. Each evaluation run record is linked directly to the parent pipeline execution for full auditability.

## Important notes

- LLM evaluation requires valid API credentials configured in platform environment variables.
- Large crawl scopes are processed in concurrent batches while adhering to provider rate limits.
- Evaluated criterion scores reflect generative search engine retrieval and citation tendencies.
- Evaluator outputs are strictly validated against Pydantic schemas before persistence to prevent corrupted scores.
