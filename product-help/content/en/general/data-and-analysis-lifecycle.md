---
id: data-and-analysis-lifecycle
version: 1
title: End-to-End Data and Analysis Lifecycle
locale: en
visibility: authenticated
contexts:
  - global
intents:
  - how does data flow through the analysis pipeline
  - what happens during an audit run
  - stages from crawl to final report
  - data lifecycle in geolyse
keywords:
  - lifecycle
  - pipeline stages
  - crawling
  - extraction
  - ocr
  - evaluation
  - synthesis
suggested_prompts:
  - "What stages does a project analysis run go through?"
  - "How is raw crawled data transformed into GEO scores?"
actions:
  - open_dashboard
  - open_projects
related_articles:
  - product-overview
  - privacy-and-data-retention
  - geo-and-generative-engine-optimization
last_reviewed: 2026-09-05
---

## Short answer

Every project audit executes through an automated, five-stage asynchronous pipeline orchestrated by Prefect, transforming raw URLs into structured GEO scores and recommendations.

## Steps

1. Stage 1 (Discovery): The crawler traverses your website within configured crawl depth and path filters, discovering HTML links and linked PDF documents.
2. Stage 2 (Content Extraction): Target web pages are fetched, HTML boilerplate is stripped, and sanitized textual content is extracted.
3. Stage 3 (PDF Processing): Discovered PDF files are downloaded and processed; scanned documents automatically pass through OCR to extract readable text.
4. Stage 4 (LLM Evaluation): Extracted page and document texts are independently assessed against the 6 canonical criteria by evaluation models.
5. Stage 5 (Synthesis): Stage findings roll up into domain-level GEO scores, radar distributions, content gap summaries, and prioritized tasks.

## What happens next?

Once synthesis finishes, the run status transitions to Completed, project overview cards refresh, and formal PDF report generation becomes available.

## Important notes

- Only one active analysis run can execute per project at any given time to avoid state collisions.
- Pipeline executions are idempotent and can be safely retried or cancelled without corrupting historical audit records.
- Intermediate crawl snapshots and evaluation logs are cataloged under the run's unique Run ID for thorough auditing.
