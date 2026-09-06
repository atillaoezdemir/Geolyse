---
id: product-overview
version: 1
title: Platform Architecture and Product Overview
locale: en
visibility: authenticated
contexts:
  - global
intents:
  - understand geolyse platform architecture
  - how geolyse evaluates websites
  - product features and workflow overview
  - end to end geolyse capabilities
keywords:
  - architecture
  - product overview
  - capabilities
  - workflow
  - evaluation pipeline
  - scoring
suggested_prompts:
  - "What are the core capabilities of GEOlyse?"
  - "How does GEOlyse evaluate websites for AI search engines?"
actions:
  - open_dashboard
  - open_projects
related_articles:
  - welcome
  - geo-and-generative-engine-optimization
  - data-and-analysis-lifecycle
last_reviewed: 2026-09-05
---

## Short answer

GEOlyse is an enterprise audit platform engineered to measure and optimize website visibility across generative AI answer engines such as ChatGPT, Perplexity, and Gemini.

## Steps

1. Data Ingestion: The platform crawls web pages and downloads linked PDF assets according to configured host boundaries and path rules.
2. Extraction and OCR: HTML markup is normalized into clean text while PDF documents undergo structural text parsing and OCR extraction.
3. Multi-Criteria LLM Evaluation: Content is systematically scored across the 6 canonical criteria (Coverage, Evidence, Coherence, Clarity, Authority, Citation).
4. Synthesis and Scoring: Individual page and document scores roll up into composite GEO Scores, identifying specific thematic gaps.
5. Actionable Governance: Actionable recommendations and exportable PDF audit reports provide concrete remediation guidance.

## What happens next?

Audit results populate the project views, providing visibility distributions, criteria radars, citation breakdowns, and global task trackers for continuous optimization.

## Important notes

- All scoring is deterministic and grounded in empirical criteria tailored for generative engine citation behavior.
- Benchmark clusters allow comparative competitive analyses across multiple institutional domains without altering underlying project records.
- Copilot operates under strict safety boundaries and cannot modify credentials or delete project data.
