---
id: force-ai-evaluation
version: 1
title: Forcing AI Evaluation on Existing Content
locale: en
visibility: authenticated
contexts:
  - global
  - admin
intents:
  - force ai evaluation
  - re-evaluate without crawl
  - bypass evaluation cache
  - refresh criteria scores
keywords:
  - force evaluation
  - bypass cache
  - re-score
  - llm evaluation
  - extracted content
suggested_prompts:
  - "How do I re-evaluate page content without re-crawling?"
  - "What does Force AI Evaluation do?"
actions:
  - open_ai_pipeline_admin
  - open_history
related_articles:
  - ai-pipeline-steps
  - manual-page-evaluation
  - analysis-failed
last_reviewed: 2026-09-05
---

## Short answer
Force AI Evaluation instructs the pipeline to bypass cached evaluation results and re-run LLM criteria scoring across existing extracted page and document snapshots without repeating the network crawl or PDF extraction stages.

## Steps
1. Open AI Pipeline Admin or access a specific project's Analysis History.
2. Select the target run or specific page record you need to re-score.
3. Click the Force AI Evaluation button located in the admin actions dropdown.
4. Choose whether to re-evaluate all six criteria or only selected criteria (such as Authority and Citation).
5. Confirm the action to dispatch evaluation jobs to the worker queue.

## What happens next?
The system retrieves previously stored document markdown from the database, feeds it to the active LLM evaluator, updates the criteria scores and recommendations, and triggers synthesis to recalculate the project GEO score.

## Important notes
Forcing AI evaluation consumes LLM API tokens. This utility is ideal when you have updated prompt templates or rubric definitions and want to see their effect on existing project data without placing load on external web servers through re-crawling.
