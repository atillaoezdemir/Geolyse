---
id: active-pipeline-run
version: 1
title: Resolving Active Pipeline Run Conflicts
locale: en
visibility: authenticated
contexts:
  - project
  - analysis
intents:
  - active pipeline run conflict
  - cannot start analysis
  - run already in progress
  - concurrent run error
keywords:
  - active run
  - conflict
  - queued
  - running
  - concurrency
  - cancel run
suggested_prompts:
  - "Why is the Start Analysis button disabled?"
  - "How do I cancel a stuck active pipeline run?"
actions:
  - open_history
related_articles:
  - analysis-failed
  - slow-analysis
  - pending-actions
last_reviewed: 2026-09-05
---

## Short answer
GEOlyse permits only one active pipeline analysis per project at a time. The Start Analysis button remains disabled whenever a run is currently Queued or Running, preventing database race conditions.

## Steps
1. Navigate to the project's Analysis History screen.
2. Check the top of the execution list for an audit tagged with a spinning blue Running or yellow Queued badge.
3. Click on the active run to monitor live task execution across pipeline stages.
4. If the run is progressing normally, wait for stage 5 (Synthesis) to finalize score calculations.
5. If the run has stalled due to worker timeout or infrastructure issues, click the red Cancel Analysis button in the run action bar.
6. Confirm cancellation to release the project concurrency lock.

## What happens next?
Cancelling an active run instructs the Prefect orchestrator to gracefully abort running worker tasks and update the run status to Cancelled, immediately enabling the Start Analysis button.

## Important notes
Never attempt to bypass concurrency locks by duplicating browser tabs. Running concurrent audits on the same root URL risks triggering IP rate limits on target university servers and corrupts incremental score comparisons.
