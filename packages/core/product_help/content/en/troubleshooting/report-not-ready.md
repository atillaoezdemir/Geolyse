---
id: report-not-ready
version: 1
title: Resolving Disabled Formal Report Generation
locale: en
visibility: authenticated
contexts:
  - project
  - reports
intents:
  - formal report button disabled
  - report not ready
  - cannot generate report
  - formal report prerequisites
keywords:
  - formal report
  - disabled
  - not ready
  - prerequisites
  - audit required
  - synthesis
suggested_prompts:
  - "Why is the Generate Formal Report button disabled?"
  - "What prerequisites are needed before creating a report?"
actions:
  - open_reports
  - open_history
related_articles:
  - no-results-yet
  - analysis-failed
  - benchmark-not-loading
last_reviewed: 2026-09-05
---

## Short answer
The Generate Formal Report button remains disabled until the project has completed at least one full pipeline analysis with successful score synthesis. Reports cannot be compiled from incomplete audits.

## Steps
1. Navigate to the Reports hub from your project sidebar menu.
2. Hover your mouse over the disabled Generate Formal Report button to read the requirement tooltip.
3. Switch to Analysis History to check whether a completed audit exists.
4. If no audit exists or the latest run failed, click Start Analysis to trigger a complete pipeline execution.
5. Wait for stage 5 (Synthesis) to complete and verify that an overall GEO score appears on your project dashboard.
6. Return to Reports; the Generate Formal Report button will now be active and clickable.

## What happens next?
Clicking the enabled report button opens the report configuration modal, allowing you to select language (English or German) and author notes before rendering the formal publication PDF.

## Important notes
Formal reports represent official audit deliverables intended for academic leadership. They require verified criteria calculations and factual citations across all six canonical criteria; draft or partial runs cannot be exported.
