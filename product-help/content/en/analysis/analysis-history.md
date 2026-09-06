---
id: analysis-history
version: 1
title: Viewing Analysis History and Audit Records
locale: en
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - view analysis history
  - audit log of past runs
  - see previous pipeline runs
  - historical analysis records
keywords:
  - history
  - analysis history
  - past runs
  - audit records
  - run logs
  - timestamps
  - timeline
suggested_prompts:
  - "Where can I view the history of past analyses?"
  - "How do I compare results from previous audit runs?"
actions:
  - open_history
  - open_project_overview
related_articles:
  - run-detail
  - pipeline-run-id
  - start-analysis
last_reviewed: 2026-09-05
---

## Short answer

The Analysis History tab provides a complete chronological ledger of every pipeline execution performed for your project, including status badges, stage durations, and run telemetry.

## Steps

1. Select your target project from the Projects list in the primary navigation.
2. Click on the Analysis History tab in the project secondary navigation header.
3. Browse the chronological list of historical analysis runs displayed in the audit table.
4. Filter runs by execution status such as Completed, Failed, or Cancelled if needed.
5. Click on any historical run row to open its full Run detail view and inspect telemetry.

## What happens next?

The Analysis History view queries all recorded pipeline runs associated with the selected project ID. Each record displays its execution timestamp, unique pipeline run UUID, final status badge, elapsed run duration, and page processing counts. Selecting an individual entry opens the deep-dive run detail screen, where you can examine stage-by-stage progression, inspect crawler logs, and review stage error traces. Historical runs remain immutable, ensuring an auditable record of website optimization progress over time.

## Important notes

- Historical runs are never automatically deleted; they remain accessible for longitudinal benchmarking.
- Active executions appear at the top of the history list with real-time pulsing progress badges.
- You can trigger new analyses or retry failed runs directly from the action controls in this view.
- Copying the pipeline run ID from any history row allows rapid cross-referencing with platform logs.
