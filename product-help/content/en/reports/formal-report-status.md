---
id: formal-report-status
version: 1
title: Formal Report Generation Statuses
locale: en
visibility: authenticated
contexts:
  - projects
  - reports
intents:
  - check report status
  - report generation progress
  - formal report lifecycle
  - queued generating completed
keywords:
  - report status
  - queued
  - generating
  - completed
  - failed
  - lifecycle
suggested_prompts:
  - "How long does formal report generation take?"
  - "What does the generating status mean for reports?"
actions:
  - open_reports
related_articles:
  - generate-formal-report
  - formal-report-failed
  - formal-report-preview
last_reviewed: 2026-09-05
---

## Short answer

A formal report progresses through four distinct lifecycle states: Queued, Generating, Completed, or Failed. The Reports screen automatically reflects state transitions as the backend synthesizes findings and builds the deliverable.

## Steps

1. Trigger report generation from the Reports screen.
2. Observe the status badge in the reports archive table.
3. Wait while the status displays Queued (waiting for worker) or Generating (LLM narrative synthesis active).
4. Once the badge changes to Completed, click the row to preview or download your audit.

## What happens next?

When status reaches Completed, the document number, file name, generation timestamp, and SHA-256 hash are permanently recorded. The in-browser preview and PDF download buttons become immediately active.

## Important notes

- Queued indicates that the generation task is scheduled and waiting for an available synthesis worker.
- Generating indicates active processing: criteria evaluation aggregation, executive text synthesis, and PDF compilation.
- If generation encounters a fatal error, the status transitions to Failed with error details displayed in the table.
