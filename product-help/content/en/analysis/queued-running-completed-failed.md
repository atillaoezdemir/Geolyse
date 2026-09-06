---
id: queued-running-completed-failed
version: 1
title: "Pipeline States: Queued, Running, Completed, and Failed"
locale: en
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - pipeline state definitions
  - queued running completed failed
  - state transitions in analysis
  - what do analysis statuses mean
keywords:
  - queued
  - running
  - completed
  - failed
  - cancelled
  - state transitions
  - lifecycle
suggested_prompts:
  - "What do the different pipeline states mean?"
  - "How does a run transition from queued to completed or failed?"
actions:
  - open_history
  - open_project_overview
related_articles:
  - pipeline-status
  - analysis-failed
  - cancel-analysis
last_reviewed: 2026-09-05
---

## Short answer

GEOlyse pipelines transition through five distinct lifecycle states: Queued, Running, Completed, Failed, and Cancelled, governing execution scheduling and data integrity.

## Steps

1. Trigger an analysis and observe its initial Queued status in Analysis History.
2. Note the transition to Running once a Prefect worker claims the task.
3. Track stage progress on the Run detail screen while the pipeline remains Running.
4. Verify the final terminal state: Completed upon success, or Failed if an error occurred.
5. Inspect the historical record, which remains permanently tagged with its terminal state.

## What happens next?

State transitions follow strict governance rules: Queued occurs immediately upon triggering, locking the project against duplicate launches. Running activates when the worker initializes the pipeline, starts emitting heartbeats, and steps through the five stages. Completed indicates that the final synthesis stage finished without unhandled exceptions, committing newly calculated metrics and releasing the lock. Failed signals that a network outage, parser crash, or API exception halted processing, capturing diagnostic records. Cancelled occurs when an administrator aborts an active run, prompting workers to cleanly terminate in-flight tasks.

## Important notes

- Terminal states (Completed, Failed, Cancelled) are permanent and immutable.
- A project's active run lock is released only when entering a terminal state.
- Retrying a Failed run does not overwrite the record; it creates or links a new execution pass.
- System health monitors reconcile orphaned runs if a worker process crashes unexpectedly.
