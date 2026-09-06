---
id: formal-report-prerequisites
version: 1
title: Formal Report Prerequisites
locale: en
visibility: authenticated
contexts:
  - projects
  - reports
intents:
  - prerequisites for formal report
  - "why can't I generate a report"
  - report generation requirements
  - audit completion prerequisites
keywords:
  - prerequisites
  - pipeline run
  - synthesis stage
  - completed status
  - requirements
  - formal report
suggested_prompts:
  - "What do I need before generating a formal report?"
  - "Why is the generate formal report button disabled?"
actions:
  - open_reports
related_articles:
  - generate-formal-report
  - formal-report-overview
  - formal-report-failed
last_reviewed: 2026-09-05
---

## Short answer

To generate a formal report, your project must have at least one successfully completed analysis run. The pipeline run must have finished all crawl, extraction, PDF evaluation, and synthesis stages without fatal errors so that comprehensive scores and content snapshots are available.

## Steps

1. Navigate to the Analysis History screen for your project.
2. Verify that at least one pipeline run displays the green Completed status badge.
3. Confirm that page findings and GEO scores are populated in the Project Overview.
4. Return to the Reports screen, where the Generate Formal Report action will be enabled.

## What happens next?

When prerequisites are met, opening the generation modal allows you to pick the source completed run and preferred report language. If an analysis run is still in progress, you must wait until synthesis finishes.

## Important notes

- Queued, running, cancelled, or failed pipeline runs cannot be used as the data source for formal reports.
- Projects with zero analyzed pages or missing LLM evaluation snapshots cannot produce an audit narrative.
- If multiple completed runs exist, GEOlyse defaults to the most recent run while allowing you to choose older runs.
