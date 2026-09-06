---
id: cancel-analysis
version: 1
title: Cancelling an Active Analysis Safely
locale: en
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - cancel analysis
  - stop running analysis
  - abort pipeline run
  - safely terminate analysis
keywords:
  - cancel
  - abort
  - cancellation safety
  - cooperative shutdown
  - stop run
  - active run
  - terminal state
suggested_prompts:
  - "How do I cancel an analysis that is currently running?"
  - "Is it safe to abort an ongoing pipeline run?"
actions:
  - open_history
  - open_project_overview
related_articles:
  - active-run-conflict
  - pipeline-status
  - rerun-analysis
last_reviewed: 2026-09-05
---

## Short answer

You can cancel an active pipeline run directly from the Analysis History or Run detail view, safely halting background workers without corrupting project data.

## Steps

1. Navigate to the Analysis History screen for your project.
2. Locate the active run entry displaying a Queued or Running status badge.
3. Click the Cancel Analysis button on the active run card or inside the Run detail view.
4. Confirm the cancellation prompt in the confirmation dialog.
5. Verify that the run status transitions cleanly to Cancelled and the project lock releases.

## What happens next?

GEOlyse dispatches a cooperative cancellation signal to the Prefect flow engine. The active worker detects the cancellation token at the next stage boundary or iteration checkpoint, safely terminating in-flight HTTP downloads or LLM requests. Partially extracted snapshots from already-completed stages are cleanly preserved or marked inactive, avoiding half-written records. The pipeline updates its status to Cancelled, records the cancellation timestamp, and releases the project concurrency lock, allowing you to start a fresh analysis immediately.

## Important notes

- Only currently Queued or Running pipelines can be cancelled; completed or failed runs cannot be altered.
- Cancellation is safe and non-destructive; existing project scores from previous completed runs remain untouched.
- Background workers may take a few seconds to terminate ongoing network requests before confirming cancellation.
- Once cancelled, an analysis cannot be resumed; you must trigger a new analysis or rerun.
