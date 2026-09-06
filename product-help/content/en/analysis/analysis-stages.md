---
id: analysis-stages
version: 1
title: The Five Analysis Pipeline Stages
locale: en
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - what are the analysis stages
  - analysis pipeline steps
  - understand 5 stages
  - how pipeline progresses
keywords:
  - stages
  - discovery
  - extraction
  - pdf processing
  - llm evaluation
  - synthesis
  - pipeline
suggested_prompts:
  - "What are the five stages of a GEOlyse analysis?"
  - "What happens during each step of the pipeline?"
actions:
  - open_history
  - open_project_overview
related_articles:
  - discovery-stage
  - llm-evaluation-stage
  - synthesis-stage
last_reviewed: 2026-09-05
---

## Short answer

The GEOlyse analysis workflow executes across five sequential stages: Discovery, Content Extraction, PDF Processing with OCR, LLM Evaluation, and Score & Recommendations Synthesis.

## Steps

1. Navigate to the Analysis History view for your selected project.
2. Click on any running or completed execution entry to open the Run detail screen.
3. Review the stage breakdown timeline displayed across the execution summary.
4. Inspect individual stage badges, processing metrics, and elapsed timestamps.
5. Track stage transitions as the pipeline advances automatically from stage one to stage five.

## What happens next?

Each stage performs a dedicated analytical function: Stage 1 (Discovery) identifies target URLs by parsing XML sitemaps and recursively exploring linked internal paths. Stage 2 (Content Extraction) fetches raw HTML, strips unwanted DOM elements, normalizes textual content, and records cryptographic hashes. Stage 3 (PDF Processing) downloads linked PDF documents, extracts embedded typography, and executes optical character recognition (OCR) on scanned pages. Stage 4 (LLM Evaluation) feeds cleaned page and document texts to language models to score the six canonical criteria (Coverage, Evidence, Coherence, Clarity, Authority, Citation). Stage 5 (Synthesis) consolidates individual scores, aggregates dimensional metrics, identifies systemic content gaps, and generates prioritized recommendations.

## Important notes

- Stages execute strictly sequentially; failure in an upstream stage halts downstream execution to prevent partial evaluations.
- If PDF processing is disabled in project settings, stage three is marked as skipped and the pipeline proceeds directly to LLM evaluation.
- Detailed logs and error traces for each stage are viewable directly within the Run detail screen.
- The pipeline architecture utilizes heartbeat signals to monitor worker liveness throughout all five stages.
