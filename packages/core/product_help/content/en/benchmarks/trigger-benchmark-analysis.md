---
id: trigger-benchmark-analysis
version: 1
title: Triggering Benchmark Analysis
locale: en
visibility: authenticated
contexts:
  - benchmarks
intents:
  - run benchmark analysis
  - start cluster audit
  - trigger comparative run
  - execute benchmark pipeline
keywords:
  - trigger analysis
  - batch audit
  - cluster pipeline
  - comparative run
  - queued runs
  - benchmarking
suggested_prompts:
  - "How do I run an analysis across all projects in a benchmark cluster?"
  - "What happens when a benchmark analysis is triggered?"
actions:
  - open_benchmarks
related_articles:
  - benchmark-analytics
  - benchmark-member-settings
  - benchmark-rankings
last_reviewed: 2026-09-05
---

## Short answer

Triggering a benchmark analysis initiates automated comparative pipeline runs across all member institutions in the cluster. The pipeline crawlers, extractors, and LLM evaluators run in sequence or parallel according to your global limit settings.

## Steps

1. Navigate to your benchmark cluster from the Benchmarks screen.
2. Inspect the member list to confirm that crawl scopes and paths are properly configured.
3. Click the Trigger Cluster Analysis button in the header toolbar.
4. Confirm execution in the modal dialog to dispatch the pipeline runs.

## What happens next?

A pipeline run is queued for each member project using its cluster-specific crawl overrides. Progress bars show crawl, PDF parsing, and score synthesis. Once complete, ranking leaderboards and criteria comparisons update automatically.

## Important notes

- Triggering a cluster audit respects global worker concurrency limits to prevent overwhelming server resources.
- If a member project already has an active run in progress, the cluster triggers runs for remaining members.
- Completed runs update both the individual project's score history and the aggregate cluster benchmark metrics.
