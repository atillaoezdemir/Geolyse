---
id: no-results-yet
version: 1
title: Handling Projects with No Analysis Results Yet
locale: en
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - no results yet
  - empty project overview
  - why are scores empty
  - first analysis for new project
keywords:
  - no results
  - empty state
  - initial audit
  - pending scan
  - new project
  - first run
  - unscored
suggested_prompts:
  - "Why does my project show no GEO scores or recommendations?"
  - "How do I generate results for a newly created project?"
actions:
  - start_analysis
  - open_project_overview
  - open_history
related_articles:
  - start-analysis
  - analysis-overview
  - analysis-duration
last_reviewed: 2026-09-05
---

## Short answer

A newly created project displays empty score indicators and placeholders until you trigger and complete its first automated pipeline analysis run.

## Steps

1. Open your newly created project from the Projects catalog.
2. Notice the empty state banner on the Project Overview indicating that no audit has occurred.
3. Click the Start Analysis button in the upper header actions to begin your initial scan.
4. Switch to the Analysis History tab to watch the five stages execute in real time.
5. Return to the Project Overview once the run reaches Completed status to inspect your baseline results.

## What happens next?

Because GEOlyse requires empirical content snapshots and multi-criteria evaluations to generate scores, metric cards remain in an unscored state until the initial run completes. Once you launch the analysis, the pipeline discovers project URLs, extracts text and PDF assets, scores criteria with LLMs, and synthesizes findings. Upon reaching Completed status, baseline GEO visibility scores, dimensional ratings, and prioritized optimization tasks populate your project dashboard immediately.

## Important notes

- Creating a project does not automatically trigger an analysis; you must start the initial audit manually.
- Empty states on the research and recommendations screens will automatically resolve once the first run finishes.
- The initial baseline run establishes the foundational benchmark against which future runs are compared.
- If your initial run fails, check website connectivity, robots.txt restrictions, and project configuration settings.
