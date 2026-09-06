---
id: generate-formal-report
version: 1
title: Generating a Formal Report
locale: en
visibility: authenticated
contexts:
  - projects
  - reports
intents:
  - generate formal report
  - create audit report
  - start report generation
  - trigger formal audit
keywords:
  - generate report
  - formal report
  - language selection
  - audit
  - narrative synthesis
  - pipeline
suggested_prompts:
  - "How do I generate a formal audit report?"
  - "Can I create a formal report from an older analysis run?"
actions:
  - open_reports
related_articles:
  - formal-report-status
  - formal-report-prerequisites
  - formal-report-language
last_reviewed: 2026-09-05
---

## Short answer

You generate a formal report directly from the Reports screen by selecting an eligible completed analysis run, choosing the deliverable language (English or German), and confirming the generation action. The pipeline asynchronously creates the narrative and renders the PDF.

## Steps

1. Go to the Reports section of your project.
2. Click the Generate Formal Report button in the header or empty state card.
3. Select the source analysis run from the dropdown menu (defaults to the latest completed audit).
4. Choose your desired output language: English or German.
5. Click Start Generation to dispatch the background synthesis worker.

## What happens next?

A new report entry is added to the history table with the Generating status. The narrative synthesis engine analyzes criteria scores, formulates recommendations, and compiles the layout into a PDF. You will see the status change to Completed.

## Important notes

- Report generation typically completes in 15 to 45 seconds depending on server capacity and LLM response times.
- Generating a report does not re-crawl the website; it uses the snapshot data captured during the selected run.
- You can safely navigate away from the page while generation runs in the background.
