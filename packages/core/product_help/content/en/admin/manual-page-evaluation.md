---
id: manual-page-evaluation
version: 1
title: Running Manual AI Page Evaluation
locale: en
visibility: authenticated
contexts:
  - global
  - admin
intents:
  - evaluate page manually
  - test llm scoring
  - manual criteria evaluation
  - run test evaluation
keywords:
  - manual evaluation
  - llm test
  - criteria scoring
  - extracted text
  - prompt test
suggested_prompts:
  - "How can I test AI evaluation on a sample page?"
  - "Can I run manual criteria scoring on custom text?"
actions:
  - open_site_fetch_admin
  - open_ai_pipeline_admin
related_articles:
  - site-fetch-overview
  - force-ai-evaluation
  - content-types-and-criteria
last_reviewed: 2026-09-05
---

## Short answer
Manual Page Evaluation allows administrators to submit custom markdown text or freshly fetched web pages directly to the LLM evaluation engine to test scoring behavior across canonical criteria without running a project audit.

## Steps
1. Open Site Fetch Admin and fetch a web page, or navigate to Manual Evaluation.
2. In the text editor panel, paste or edit the markdown content you want to evaluate.
3. Select which of the six canonical criteria to evaluate (Coverage, Evidence, Coherence, Clarity, Authority, Citation).
4. Select the target document persona: Web Page or Academic Document.
5. Click Run Evaluation to send the payload to the LLM scoring service.
6. Review the resulting numerical scores, qualitative reasoning, and highlighted evidence quotes.

## What happens next?
The LLM evaluates the payload synchronously using active prompt templates and displays individual criterion scores alongside generated recommendations and evidence citations.

## Important notes
Manual evaluations are strictly for administrative calibration and testing. Scores generated in this sandbox are not saved to any project dashboard, do not alter historical data, and do not consume project run quotas.
