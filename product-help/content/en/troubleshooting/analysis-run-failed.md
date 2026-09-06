---
id: analysis-run-failed
version: 1
title: Diagnosing and Resolving Failed Analysis Runs
locale: en
visibility: authenticated
contexts:
  - project
  - analysis
intents:
  - analysis failed
  - pipeline run error
  - fix failed audit
  - diagnose analysis error
keywords:
  - analysis failed
  - error
  - pipeline run
  - stage failure
  - retry
  - prefect
suggested_prompts:
  - "Why did my project analysis fail?"
  - "How do I retry a failed analysis run?"
actions:
  - open_history
  - contact_support
related_articles:
  - active-pipeline-run
  - slow-analysis
  - contact-support
last_reviewed: 2026-09-05
---

## Short answer
An analysis run fails when an unrecoverable error occurs during one of the five pipeline stages, such as an unreachable root domain, severe network timeouts, or repeated LLM provider rate limits.

## Steps
1. Navigate to your project's Analysis History tab from the sidebar.
2. Locate the run marked with the red Failed status badge and click on it.
3. Inspect the Stage Breakdown card to pinpoint exactly which stage encountered the error (Discovery, Extraction, PDF Processing, LLM Evaluation, or Synthesis).
4. Review the Error Logs console beneath the stage monitor to read the exception stack trace and HTTP response status codes.
5. If the failure was transient (such as a temporary network blip), click the Retry Run button in the top right corner.

## What happens next?
Retrying an analysis queues a fresh pipeline execution in Prefect. Intermediate artifacts from healthy stages may be reused depending on your pipeline cache settings, expediting the run.

## Important notes
Common causes include remote server firewalls blocking crawler IP addresses (returning HTTP 403), unreachable sitemap XML URLs, or corrupt PDF structures. If the failure persists after a retry, verify crawler reachability using Site Fetch Admin or contact support with the unique Pipeline Run UUID.
