---
id: analysis-limits
version: 1
title: Configuring Global Analysis Limits and Concurrency
locale: en
visibility: authenticated
contexts:
  - global
  - admin
intents:
  - configure analysis limits
  - set crawler concurrency
  - manage worker limits
  - rate limit settings
keywords:
  - analysis limits
  - concurrency
  - worker pool
  - rate limits
  - crawler timeout
suggested_prompts:
  - "Where do I configure crawler concurrency and timeouts?"
  - "How do I prevent pipeline workers from overloading external servers?"
actions:
  - open_ai_pipeline_admin
related_articles:
  - ai-pipeline-overview
  - slow-analysis
  - admin-safety
last_reviewed: 2026-09-05
---

## Short answer
Analysis Limits settings regulate concurrent crawler threads, per-domain request rate limits, maximum crawl depth defaults, request timeouts, and LLM query batching across the entire GEOlyse installation.

## Steps
1. Navigate to AI Pipeline Admin and switch to the Limits tab.
2. Adjust Concurrent Crawl Workers to set the maximum number of parallel HTTP connections.
3. Configure Domain Rate Limiting (in milliseconds between requests) to prevent tripping remote firewalls.
4. Set Request Timeout boundaries to terminate unresponsive external server connections.
5. Define Maximum PDF File Size to avoid processing oversized documents.
6. Click Save Limits to update the global worker rules.

## What happens next?
The Prefect pipeline orchestrator and crawler worker pools apply the updated limits to all active and newly queued analysis runs, ensuring compliant, polite crawling.

## Important notes
Decreasing concurrency and increasing request delays prevents audited university servers from returning HTTP 429 rate limit errors, but increases total audit time. Higher concurrency requires adequate host memory and outbound network bandwidth.
