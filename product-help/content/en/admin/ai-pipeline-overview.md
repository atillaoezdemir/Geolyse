---
id: ai-pipeline-overview
version: 1
title: AI Pipeline Administration Overview
locale: en
visibility: authenticated
contexts:
  - global
  - admin
intents:
  - manage ai pipeline
  - view pipeline stages
  - configure llm evaluation
  - inspect ai pipeline
keywords:
  - pipeline
  - stages
  - llm
  - evaluation
  - admin
  - configuration
suggested_prompts:
  - "How does the AI pipeline administration work?"
  - "Where can I see all AI pipeline evaluation stages?"
actions:
  - open_ai_pipeline_admin
  - open_dashboard
related_articles:
  - ai-pipeline-prompts
  - ai-pipeline-steps
  - analysis-limits
last_reviewed: 2026-09-05
---

## Short answer
The AI Pipeline Administration center provides centralized governance over automated audit stages, LLM prompt templates, canonical criteria mappings, and execution limits. Administrators use this interface to inspect worker throughput and calibrate how GEOlyse analyzes web pages and academic PDFs.

## Steps
1. Open the left navigation menu and select AI Pipeline Admin.
2. Review the top status summary card displaying active Prefect worker pool capacity and current job throughput.
3. Switch between the Stages, Prompts, and Limits tabs to review your current configuration parameters.
4. Verify that each active stage connects to the designated evaluation models and parser services.
5. Click Save Configuration if you make any adjustments to global pipeline properties.

## What happens next?
Updated configurations are stored immediately in the administrative settings store. Newly scheduled pipeline runs pull these active configurations when executing analysis tasks across all monitored projects.

## Important notes
Modifying pipeline parameters never alters completed historical audit runs. Past project scores remain completely immutable. Furthermore, because GEOlyse operates on a single-admin authentication model, any changes made in this admin console apply globally to all subsequent pipeline executions across the platform.
