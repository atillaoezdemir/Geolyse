---
id: analysis-duration
version: 1
title: Analysis Duration Factors and Execution Times
locale: en
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - how long does analysis take
  - analysis duration factors
  - why is pipeline taking so long
  - speed up analysis
keywords:
  - duration
  - run time
  - ocr processing
  - pdf volume
  - page count
  - llm rate limits
  - performance
suggested_prompts:
  - "How long does a complete website analysis typically take?"
  - "What factors influence the duration of a pipeline run?"
actions:
  - open_history
  - open_project_overview
related_articles:
  - pdf-processing-stage
  - analysis-stages
  - pipeline-status
last_reviewed: 2026-09-05
---

## Short answer

The duration of an analysis run depends primarily on your project crawl limits, the total volume of discovered pages, scanned PDF documents requiring OCR, and LLM provider throughput.

## Steps

1. Open the Analysis History view to inspect elapsed run durations across previous audits.
2. Click on a specific run to view the individual time spent in each of the five stages.
3. Identify stages with prolonged runtimes, such as PDF Processing or LLM Evaluation.
4. Adjust project settings—such as maximum URL crawl limits or disabling PDF processing—if faster runs are needed.
5. Launch a new analysis to verify improved execution speed under updated parameters.

## What happens next?

During execution, each stage requires proportional processing time: Discovery typically finishes within seconds to a couple of minutes depending on sitemap size. Content Extraction scales with page count and server latency, usually completing in 1–5 minutes. PDF Processing extracts digital text quickly, but scanned documents requiring OCR can add significant processing time. LLM Evaluation submits batch prompts to the language model; provider rate limits and total page volume determine duration. Synthesis compiles database metrics and recommendations within a few seconds.

## Important notes

- Average runs for small-to-medium sites complete in 5 to 15 minutes; large portals with many PDFs take longer.
- You can navigate away from GEOlyse while an analysis runs; background processing continues independently.
- Lowering maximum crawl limits or disabling OCR accelerates runtimes without affecting platform stability.
- Rate-limiting mechanisms automatically throttle LLM requests to prevent quota exhaustion.
