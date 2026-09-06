---
id: slow-analysis
version: 1
title: Investigating Slow-Running Pipeline Analyses
locale: en
visibility: authenticated
contexts:
  - project
  - analysis
intents:
  - slow analysis
  - audit taking too long
  - pipeline stuck
  - speed up crawl
keywords:
  - slow analysis
  - performance
  - ocr delay
  - crawl limits
  - duration
  - worker throughput
suggested_prompts:
  - "Why is my project analysis taking hours to finish?"
  - "How can I speed up audit execution for large websites?"
actions:
  - open_history
  - open_ai_pipeline_admin
related_articles:
  - analysis-limits
  - analysis-failed
  - pdf-processing-failed
last_reviewed: 2026-09-05
---

## Short answer
Analysis runs take longer when auditing websites with extensive page depths, hundreds of linked academic PDFs requiring optical character recognition (OCR), or strict remote server rate limits that throttle crawler requests.

## Steps
1. Navigate to Analysis History and click on the running audit.
2. Inspect the Stage Breakdown to identify which stage is consuming the most time.
3. If the run is in stage 3 (PDF Processing), check whether high-resolution scanned PDFs are triggering CPU-heavy OCR fallback flows.
4. If stage 4 (LLM Evaluation) is slow, check whether external LLM API rate limits are queuing requests.
5. For future runs, open Project Settings to lower the Maximum Crawl Depth and URL Limit parameters.
6. If permissible, disable deep OCR in AI Pipeline Admin to accelerate document parsing.

## What happens next?
Adjusting crawl limits in Project Settings or worker concurrency in AI Pipeline Admin takes effect on subsequent runs, dramatically reducing overall pipeline duration.

## Important notes
University websites often contain massive PDF archives of degree program handbooks and research papers. Limiting the crawl scope to specific URL path prefixes (such as /academics) prevents the crawler from indexing thousands of non-essential administrative documents.
