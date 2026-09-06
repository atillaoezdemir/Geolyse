---
id: start-analysis
version: 1
title: Starting a Project Analysis
locale: en
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - start analysis
  - run project audit
  - trigger website scan
  - begin evaluation run
keywords:
  - start analysis
  - trigger run
  - prefect flow
  - project overview
  - audit
  - launch
suggested_prompts:
  - "How do I start an analysis for my project?"
  - "Where can I trigger a new website scan?"
actions:
  - start_analysis
  - open_history
  - open_project_overview
related_articles:
  - analysis-stages
  - analysis-overview
  - active-run-conflict
last_reviewed: 2026-09-05
---

## Short answer

You can start a new website analysis from the Project Overview screen or the Analysis History view by triggering the primary action button to audit your configured domain.

## Steps

1. Open the Projects directory from the main sidebar navigation.
2. Click on the project name you wish to analyze to load its Project Overview.
3. Verify that your root URL, sitemap path, and crawl limits are properly configured.
4. Click the Start Analysis action button located in the top action bar.
5. Confirm the execution prompt to dispatch the pipeline run to the background queue.

## What happens next?

GEOlyse verifies that no other analysis is currently active for this project, generates a unique pipeline run identifier, and marks the run status as Queued. The Prefect orchestration worker picks up the job, switches its state to Running, and launches the discovery stage. You are redirected to the Analysis History screen, where you can watch live stage transitions, monitor page counters, and inspect telemetry. When all five stages finish, newly calculated GEO scores and actionable recommendations populate your project screens.

## Important notes

- Analysis runs require an authenticated administrator session.
- If an existing run is currently queued or running, the system returns a conflict error and prevents a duplicate run.
- Ensure your web server is publicly accessible and not blocking automated user-agents or crawler IP addresses.
- To abort an unwanted execution after starting, use the cancellation action available on the active run card.
