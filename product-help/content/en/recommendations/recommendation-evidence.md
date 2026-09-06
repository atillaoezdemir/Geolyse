---
id: recommendation-evidence
version: 1
title: Examining Underlying Evidence and AI Rationale
locale: en
visibility: authenticated
contexts:
  - recommendations
  - tasks
  - projects
intents:
  - view recommendation evidence
  - why it matters explanation
  - inspect llm rationale
  - underlying citations for task
keywords:
  - evidence
  - rationale
  - quotes
  - citations
  - why it matters
  - llm feedback
suggested_prompts:
  - "How do I see why a recommendation was created?"
  - "Where can I find the quote from my website that triggered a task?"
  - "What is the 'Why it matters' explanation in recommendations?"
actions:
  - open_recommendations
related_articles:
  - evidence
  - page-recommendations
  - pdf-recommendations
last_reviewed: 2026-09-05
---

## Short answer

GEOlyse provides concrete evidence for every recommendation, pairing diagnostic findings with exact extracted text quotes, affected URLs, and an explicit "Why it matters" explanation of how the issue affects generative engine retrieval.

## Steps

1. Open the **Recommendations panel** for your project.
2. Expand the accordion for the web page or PDF document you wish to examine.
3. Read the **Why it matters** section below the task title to understand the generative search engine implications.
4. Click **View AI Solution Assistant** to inspect the relevant text excerpt identified during scraping.
5. Review the specific criteria tags (such as Evidence, Coverage, or Clarity) linked to the finding.

## What happens next?

Reviewing the exact evidence excerpt enables content editors to locate and correct deficient paragraphs in the CMS without guesswork.

## Important notes

- Diagnostic evidence is generated directly by Stage 4 (LLM Evaluation) based on factual content snapshots extracted from your live URLs.
- If a recommendation cites missing content (such as absent fee schedules), the evidence section highlights the query intent that returned no matching text.
- Evidence snippets can be copied directly to your clipboard using the Copy Snippet button for rapid distribution to editorial teams.
