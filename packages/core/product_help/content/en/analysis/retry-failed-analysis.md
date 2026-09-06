---
id: retry-failed-analysis
version: 1
title: Retrying a Failed Analysis Run
locale: en
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - retry failed analysis
  - how to retry pipeline
  - resume failed run
  - retry vs rerun analysis
keywords:
  - retry
  - failed run
  - resume
  - backoff
  - cached snapshots
  - transient error
  - rerun vs retry
suggested_prompts:
  - "How do I retry an analysis that failed?"
  - "What is the difference between retrying and rerunning an analysis?"
actions:
  - open_history
  - open_project_overview
related_articles:
  - analysis-failed
  - rerun-analysis
  - pipeline-status
last_reviewed: 2026-09-05
---

## Short answer

Retrying a failed analysis resumes processing by re-executing failed stages using previously cached snapshots and discovered assets where possible, avoiding redundant crawling.

## Steps

1. Navigate to the Analysis History screen and find the run displaying a Failed status.
2. Click on the failed run to review the error message and failing stage in Run detail.
3. Address external causes if needed, such as server availability or API credentials.
4. Click the Retry Analysis action button in the header of the failed run view.
5. Monitor the newly dispatched execution as it re-evaluates failed components.

## What happens next?

The pipeline checks eligibility for a retry, ensuring no backoff cooldown is active and no other run is running. It initializes a new execution pass linked to the original context. Unlike a full rerun, the retry mechanism reuses verified URL discovery records and valid content snapshots already saved in the database, jumping directly to the failed stage (such as PDF OCR or LLM evaluation). If transient issues like network timeouts or provider rate limits have resolved, the remaining stages finish successfully and compute final scores.

## Important notes

- Retries apply exponential backoff if the system recently encountered API rate limits (HTTP 429).
- If website markup changed fundamentally, trigger a fresh Rerun instead of retrying a cached run.
- You cannot retry an analysis while another active execution is in progress for the same project.
- Each retry attempt generates its own telemetry record to maintain a transparent audit trail.
