---
id: analysis-overview
version: 1
title: Overview of GEOlyse Analysis Pipelines
locale: en
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - understand analysis pipeline
  - how analysis works in geolyse
  - overview of website audit
  - what is the analysis workflow
keywords:
  - pipeline
  - orchestration
  - prefect
  - audit
  - workflow
  - stages
  - architecture
suggested_prompts:
  - "How does the GEOlyse analysis pipeline work?"
  - "What are the core components of an analysis run?"
actions:
  - open_history
  - start_analysis
  - open_project_overview
related_articles:
  - analysis-stages
  - start-analysis
  - pipeline-status
last_reviewed: 2026-09-05
---

## Short answer

The GEOlyse analysis pipeline is an automated Prefect-orchestrated audit system that systematically crawls, extracts, processes, and evaluates your website content against Generative Engine Optimization criteria.

## Steps

1. Select your target project from the Projects catalog in the primary navigation.
2. Review your configured crawl boundaries, sitemap links, and allowed domains on the Project Overview.
3. Click the Start Analysis action button to initialize a new evaluation cycle.
4. Open the Analysis History view to watch the execution pipeline progress across its five sequential stages.
5. Inspect the refreshed GEO scores, benchmark metrics, and prioritized optimization recommendations upon completion.

## What happens next?

GEOlyse creates an immutable pipeline run record identified by a unique UUID and dispatches a background task to the Prefect workflow engine. The pipeline advances sequentially through five structured stages: URL discovery, HTML content extraction, PDF processing with optical character recognition (OCR), multi-criteria LLM evaluation, and final score and recommendation synthesis. All extracted textual snapshots, parsed PDFs, and individual page evaluations are saved to the persistent database. When the final synthesis finishes, global project health metrics update automatically across the dashboard.

## Important notes

- Only authenticated administrators can initiate or configure analysis pipeline executions.
- Each project enforces a strict concurrency lock; concurrent runs are rejected to prevent conflicting audit states.
- Running an analysis consumes background worker capacity and external LLM provider quota according to project crawl limits.
- Historical run records remain permanently archived in Analysis History for retrospective auditing and compliance tracking.
