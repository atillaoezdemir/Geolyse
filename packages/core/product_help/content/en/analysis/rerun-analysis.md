---
id: rerun-analysis
version: 1
title: Rerunning a Full Analysis
locale: en
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - rerun analysis
  - trigger full re-analysis
  - re-scan website after changes
  - difference rerun and retry
keywords:
  - rerun
  - fresh audit
  - re-analysis
  - updated content
  - website changes
  - new run
  - benchmark history
suggested_prompts:
  - "When should I trigger a rerun of my project analysis?"
  - "How does a rerun differ from retrying a failed run?"
actions:
  - start_analysis
  - open_history
  - open_project_overview
related_articles:
  - retry-failed-analysis
  - start-analysis
  - active-run-conflict
last_reviewed: 2026-09-05
---

## Short answer

Rerunning an analysis initiates an entirely new, end-to-end evaluation cycle from scratch, re-crawling all current website content to measure the impact of recent changes.

## Steps

1. Implement and publish updates or optimizations on your live website.
2. Navigate to your project's Project Overview or Analysis History view.
3. Click the Start Analysis or Rerun Analysis action button in the upper action bar.
4. Confirm the execution prompt to register a fresh pipeline run.
5. Track the five stages as fresh snapshots are downloaded and evaluated.

## What happens next?

Unlike a retry—which resumes failed stages from cached snapshots—a rerun completely re-initiates Stage 1 Discovery, re-fetching sitemaps, crawling active pages, extracting current HTML and PDF text, and conducting fresh LLM evaluations. Cryptographic hashing detects modified text sections and flags newly added or deleted pages. Once Stage 5 Synthesis completes, new GEO scores and updated recommendations are published, establishing new benchmark comparison points against earlier audit runs.

## Important notes

- Use Rerun after completing website recommendations to verify score improvements and content fixes.
- A rerun executes all five pipeline stages in full, consuming standard crawler bandwidth and LLM quotas.
- Previous historical runs are never overwritten; they remain intact for historical comparison.
- You must wait for any active run to reach a terminal state before starting a rerun.
