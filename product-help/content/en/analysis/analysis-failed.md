---
id: analysis-failed
version: 1
title: Diagnosing and Resolving Failed Analyses
locale: en
visibility: authenticated
contexts:
  - projects
  - analysis
  - troubleshooting
intents:
  - analysis failed
  - why did my analysis fail
  - diagnose pipeline failure
  - troubleshoot failed run
keywords:
  - failed
  - pipeline failure
  - network timeout
  - crawler error
  - llm error
  - diagnostics
  - troubleshooting
suggested_prompts:
  - "Why did my analysis fail and how do I fix it?"
  - "Where can I find error messages for a failed run?"
actions:
  - open_history
  - contact_support
  - open_project_overview
related_articles:
  - retry-failed-analysis
  - run-detail
  - queued-running-completed-failed
last_reviewed: 2026-09-05
---

## Short answer

When an analysis fails, GEOlyse halts execution safely, records diagnostic error details, and preserves existing project data while allowing administrators to troubleshoot and retry.

## Steps

1. Open the Analysis History tab and locate the run flagged with a red Failed badge.
2. Click the failed run record to open its Run detail diagnostic view.
3. Identify the specific pipeline stage where execution halted (e.g. Discovery or LLM Evaluation).
4. Read the sanitized error summary and failure reason displayed on the stage card.
5. Correct the underlying problem (such as server firewalls or API keys) and click Retry Analysis.

## What happens next?

Upon encountering an unrecoverable exception—such as a persistent network timeout, invalid sitemap formatting, OCR dependency error, or LLM service failure—the pipeline marks the active stage and overall run as Failed. It captures error codes, exception types, and diagnostic timestamps before cleanly terminating background processes. Existing scores and recommendations from earlier successful runs remain untouched. Once you remediate the issue, you can retry the run or initiate a fresh execution.

## Important notes

- A failed run never overwrites or invalidates existing published project scores from previous audits.
- Common failure causes include target website downtime, aggressive bot blocking, and AI provider rate limits.
- The Run detail screen sanitizes internal stack traces to protect platform secrets and credentials.
- If errors persist across multiple retries, contact system support with the specific pipeline run UUID.
