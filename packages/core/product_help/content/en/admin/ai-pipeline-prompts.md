---
id: ai-pipeline-prompts
version: 1
title: Managing AI Pipeline Prompt Templates
locale: en
visibility: authenticated
contexts:
  - global
  - admin
intents:
  - edit llm prompts
  - change evaluation prompts
  - update ai prompt template
  - manage criteria prompts
keywords:
  - prompts
  - llm templates
  - criteria evaluation
  - scoring prompts
  - system prompt
suggested_prompts:
  - "How do I edit pipeline prompt templates?"
  - "Which prompts evaluate the six canonical criteria?"
actions:
  - open_ai_pipeline_admin
related_articles:
  - ai-pipeline-overview
  - content-types-and-criteria
  - admin-safety
last_reviewed: 2026-09-05
---

## Short answer
The AI Pipeline Prompts manager allows platform administrators to inspect and refine system and user prompt templates used by language models during content evaluation. These prompts guide how models score content against canonical criteria like Coverage, Evidence, and Authority.

## Steps
1. Navigate to AI Pipeline Admin and select the Prompts tab.
2. Select the evaluation stage and choose the target criterion you wish to examine.
3. Review the prompt template editor containing variable placeholders such as document markdown, headings, and metadata.
4. Modify evaluation instructions, scoring bands, or rubric guidelines as needed.
5. Test the updated prompt against sample text using the test drawer before saving.
6. Click Save Prompt to deploy the updated template.

## What happens next?
Future pipeline runs use the updated prompt template when evaluating extracted content. The evaluation worker transmits the rendered prompt to the LLM and parses the structured response into criteria scores.

## Important notes
Prompt adjustments directly impact future scoring distributions. Always preserve required JSON output schemas in your prompt instructions so downstream synthesis flows can parse scores and evidence quotes correctly. Historical evaluations are never updated retroactively.
