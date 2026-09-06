---
id: active-run-conflict
version: 1
title: Active Run Conflict and Concurrency Protection
locale: en
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - active run conflict
  - cannot start analysis already running
  - concurrent pipeline runs blocked
  - active_pipeline_run_exists error
keywords:
  - conflict
  - active run
  - concurrency
  - 409 conflict
  - singleton run
  - mutex
  - lock
suggested_prompts:
  - "Why am I prevented from starting another analysis?"
  - "How does GEOlyse prevent concurrent runs on the same project?"
actions:
  - open_history
  - open_project_overview
related_articles:
  - cancel-analysis
  - start-analysis
  - pipeline-status
last_reviewed: 2026-09-05
---

## Short answer

GEOlyse permits only one active analysis per project at any time, returning a 409 Conflict error if you attempt to launch another run while an audit is Queued or Running.

## Steps

1. Attempting to click Start Analysis while another run is active displays an active run notification.
2. Navigate to the Analysis History screen to locate the currently executing pipeline.
3. Check the status badge to determine whether the active run is Queued or actively Running.
4. Wait for the active execution to reach a terminal state (Completed, Failed, or Cancelled).
5. If the active run was started by mistake, click Cancel Analysis to release the concurrency lock immediately.

## What happens next?

When a run request arrives, the API queries for existing pipeline records for that project with a non-terminal status. If an active run exists, the backend raises an ActivePipelineRunConflictError (HTTP 409 Conflict) containing the active run UUID and status details. This strict singleton pattern protects database consistency, avoids duplicate crawl traffic on your host servers, and prevents race conditions in score synthesis. Once the active execution concludes or is cancelled, the project mutex unlocks automatically.

## Important notes

- The active run restriction applies on a per-project basis; audits for distinct projects run in parallel without conflicts.
- If a background worker terminates unexpectedly, an automated reconciler marks orphaned runs as Failed to release the lock.
- Do not attempt to force concurrent runs via direct API calls; the backend strictly enforces single-run mutexes.
- Cancelling an active run frees the lock within seconds, allowing an immediate new execution.
