---
id: formal-report-history
version: 1
title: Formal Report Archive and History
locale: en
visibility: authenticated
contexts:
  - projects
  - reports
intents:
  - view report history
  - access past formal reports
  - find archived reports
  - immutable report versions
keywords:
  - report history
  - archive
  - document number
  - immutable records
  - audit trail
  - past versions
suggested_prompts:
  - "Where are previously generated formal reports stored?"
  - "Can old formal reports be overwritten or lost?"
actions:
  - open_reports
related_articles:
  - download-formal-report
  - formal-report-preview
  - reports-overview
last_reviewed: 2026-09-05
---

## Short answer

The Formal Report Archive provides a permanent, chronological record of every formal audit report generated for your project. Because reports are strictly immutable, past audits can never be overwritten, altered, or lost.

## Steps

1. Open the Reports view in your project.
2. Scroll to the Formal Reports Archive table below the generation controls.
3. Browse through past reports sorted chronologically by generation timestamp.
4. Check the Document Number, Archive Version, Language, and SHA-256 verification hash.
5. Click on any report row to open its preview or download the exact historical PDF.

## What happens next?

Opening an archived report restores the exact audit state and AI narrative as it existed on the day of generation, allowing university leadership to demonstrate longitudinal improvements over time.

## Important notes

- Archived reports remain intact even if subsequent website re-analyses yield different scores.
- Each archive row displays its source pipeline run ID, linking the report directly to underlying crawl snapshots.
- Reports cannot be manually modified, preserving complete compliance and auditing integrity.
