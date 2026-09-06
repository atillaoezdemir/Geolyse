---
id: pipeline-run-id
version: 1
title: Locating and Using the Pipeline Run Identifier (UUID)
locale: en
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - where is pipeline run id
  - find run uuid
  - how to get pipeline run identifier
  - use run id for troubleshooting
keywords:
  - run id
  - pipeline run id
  - uuid
  - identifier
  - audit reference
  - troubleshooting
  - telemetry
suggested_prompts:
  - "Where can I find the unique Run ID for an analysis?"
  - "How is the pipeline run UUID used during diagnostics?"
actions:
  - open_history
  - contact_support
  - open_project_overview
related_articles:
  - run-detail
  - analysis-history
  - analysis-failed
last_reviewed: 2026-09-05
---

## Short answer

The Pipeline Run ID is a unique UUID assigned to every analysis execution, serving as the canonical reference for tracking telemetry, inspecting stage logs, and troubleshooting.

## Steps

1. Navigate to the Analysis History screen for your target project.
2. Locate the specific execution entry in the historical runs table.
3. Find the UUID string displayed in the Run ID column or inside the Run detail header.
4. Click the Copy ID icon adjacent to the UUID to copy the value to your clipboard.
5. Reference this UUID when querying system logs or contacting support regarding run diagnostics.

## What happens next?

Every time an analysis is triggered, GEOlyse generates a random Version 4 UUID that anchors all downstream database records—including crawl snapshots, PDF documents, criteria scores, and Prefect flow execution logs. The user interface displays this identifier across the Analysis History table, the Run detail page header, and individual error dialogs. Using this UUID, administrators can query database tables directly, filter Prefect orchestration logs, or share exact references with technical support.

## Important notes

- Run IDs are globally unique, immutable, and permanently attached to their respective audit records.
- The pipeline run UUID is distinct from the Project ID, which identifies the overarching website workspace.
- Provide the full 36-character UUID when reporting pipeline anomalies or requesting diagnostic assistance.
- Copilot can look up execution details directly if you provide the relevant pipeline run identifier.
