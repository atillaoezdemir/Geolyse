---
id: run-detail
version: 1
title: Inspecting Run Details and Stage Telemetry
locale: en
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - view run detail
  - inspect pipeline execution
  - stage metrics and counters
  - check run logs and telemetry
keywords:
  - run detail
  - telemetry
  - stage metrics
  - counters
  - run logs
  - execution breakdown
  - prefect
suggested_prompts:
  - "How do I view detailed telemetry for an analysis run?"
  - "What information is shown on the run detail page?"
actions:
  - open_history
  - open_project_overview
related_articles:
  - pipeline-status
  - analysis-history
  - pipeline-run-id
last_reviewed: 2026-09-05
---

## Short answer

The Run detail view presents comprehensive diagnostics and telemetry for a specific pipeline execution, breaking down stage milestones, error messages, and document counters.

## Steps

1. Navigate to the Analysis History screen for your project.
2. Click on the target execution record or active run card to open its detail view.
3. Review the header metadata displaying the pipeline run UUID, total duration, and current status.
4. Inspect the five stage cards to examine individual stage statuses, start times, and finish times.
5. Scroll to the telemetry section to view discovered URL counts, parsed PDFs, and evaluation logs.

## What happens next?

GEOlyse loads the complete state machine snapshot for the chosen pipeline run ID. The interface visually outlines the progression through Discovery, Content Extraction, PDF Processing, LLM Evaluation, and Synthesis. For each completed or running stage, you can view specific metric counters such as total crawled links, cleaned text snapshots, OCR operations, and scored pages. If a stage encounters exceptions, sanitized error messages and diagnostic trace summaries appear inside the affected stage card.

## Important notes

- For actively running pipelines, stage cards refresh automatically via background polling.
- If an execution fails, the Run detail view highlights the exact failure point to guide remediation.
- Cancellation and retry controls are prominently accessible from the top action bar of this view.
- Telemetry records preserve operational metrics for post-mortem analysis and performance tuning.
