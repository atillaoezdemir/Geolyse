---
id: project-status-vs-analysis-status
version: 1
title: Project Status vs. Analysis Pipeline Status
locale: en
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - difference project and analysis status
  - project status vs pipeline status
  - why is project active but run failed
  - understand status indicators
keywords:
  - project status
  - pipeline status
  - active inactive archived
  - queued running completed failed
  - lifecycle vs execution
  - status difference
suggested_prompts:
  - "What is the difference between project status and analysis status?"
  - "Why does my project say Active even though the latest run failed?"
actions:
  - open_projects
  - open_project_overview
related_articles:
  - project-status
  - projects-overview
last_reviewed: 2026-09-05
---

## Short answer

Project status describes the administrative lifecycle of a web property (Active, Inactive, Archived), whereas analysis status reflects the real-time execution state of a specific pipeline run (Queued, Running, Completed, Failed).

## Steps

1. Observe the **Project Status** badge on the Projects catalog or Project Settings to verify whether audits are permitted.
2. Navigate to **Project Overview** or **Analysis History** to inspect individual pipeline execution runs.
3. Review the **Pipeline Status** indicator for the latest run to monitor current processing stages.
4. If a pipeline run indicates **Failed**, inspect run logs to troubleshoot crawler timeouts or rate limits, knowing the project itself remains **Active**.
5. Trigger a new analysis run whenever you are ready, without altering project lifecycle settings.

## What happens next?

A project remains in Active status regardless of individual pipeline outcomes. When a new run completes successfully, new score data replaces previous run findings on the dashboard.

## Important notes

- A failed pipeline run never deactivates, archives, or deletes your project.
- Excluding URLs from crawl scope changes future crawl boundaries but has zero effect on project status.
- Deleting a benchmark cluster never alters the project status or pipeline history of member projects.
