---
id: pipeline-status
version: 1
title: Understanding Pipeline Execution Status
locale: en
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - what is pipeline status
  - check analysis status
  - understanding run badges
  - is my analysis running
keywords:
  - pipeline status
  - status badge
  - execution state
  - monitoring
  - progress indicator
  - heartbeat
suggested_prompts:
  - "What does the current pipeline status mean?"
  - "How do I know if an analysis is still progressing?"
actions:
  - open_history
  - open_project_overview
related_articles:
  - queued-running-completed-failed
  - run-detail
  - active-run-conflict
last_reviewed: 2026-09-05
---

## Short answer

Pipeline status indicators convey the real-time operational state of your analysis runs, enabling you to track background progress from initial queuing to final completion.

## Steps

1. Open your project and look at the status indicator in the top header or Project Overview.
2. Navigate to the Analysis History tab to view the status badge beside each execution entry.
3. Hover over or click a status badge to read extended state descriptions and timestamps.
4. Open the Run detail screen for real-time stage-level status breakdowns.
5. Watch for badge color changes as the pipeline transitions across operational states.

## What happens next?

Whenever an analysis is triggered, GEOlyse updates the pipeline run state machine in the database. Status badges update progressively: Queued (amber) indicates the execution request has been registered and awaits an available Prefect worker. Running (blue) shows workers are actively executing one of the five pipeline stages and emitting heartbeat signals. Completed (green) confirms all five stages finished successfully and updated scores are published. Failed (red) warns that an unrecoverable exception halted processing. Cancelled (gray) marks runs terminated early by an administrator.

## Important notes

- The system monitors worker liveness; if a worker stops reporting heartbeats, the reconciler flags the run.
- Project screens reflect the status of the latest completed run for score displays while an active run is in progress.
- Only one run per project can reside in Queued or Running state simultaneously.
- Status badges use standard color-coded indicators for quick visual scanning across all screens.
