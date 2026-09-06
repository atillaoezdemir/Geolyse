---
id: export-report-data
version: 1
title: Exporting Audit Data (CSV and JSON)
locale: en
visibility: authenticated
contexts:
  - projects
  - reports
intents:
  - export raw audit data
  - download csv score data
  - export json findings
  - extract project evaluation data
keywords:
  - export data
  - csv export
  - json export
  - raw scores
  - page findings
  - data extraction
suggested_prompts:
  - "How can I export audit data to Excel or CSV?"
  - "What data formats are available for exporting results?"
actions:
  - open_reports
related_articles:
  - reports-overview
  - download-formal-report
  - share-results
last_reviewed: 2026-09-05
---

## Short answer

GEOlyse enables you to export structured audit data in CSV and JSON formats from the Reports area. Exports include overall scores, criteria metrics across all six canonical criteria, page findings, and recommendation tasks.

## Steps

1. Navigate to the Reports screen in your project.
2. Scroll to the Data Exports section.
3. Choose your desired export type: Score Summary (CSV), Page Findings (CSV), or Complete Run Snapshot (JSON).
4. Click the Export button to immediately download the generated data file.

## What happens next?

The exported CSV file can be opened directly in Microsoft Excel, Google Sheets, or business intelligence tools. JSON exports contain the complete structured evaluation graph for automated processing or archival.

## Important notes

- CSV exports are formatted with UTF-8 encoding to preserve special characters and German umlauts.
- Exports reflect the findings of the latest completed analysis run unless a historical run is explicitly selected.
- Exported files contain no sensitive credentials or authentication tokens.
