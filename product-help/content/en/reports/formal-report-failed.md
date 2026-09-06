---
id: formal-report-failed
version: 1
title: Troubleshooting Failed Formal Reports
locale: en
visibility: authenticated
contexts:
  - projects
  - reports
intents:
  - report generation failed
  - troubleshoot failed formal report
  - retry failed report
  - report error resolution
keywords:
  - failed report
  - troubleshooting
  - retry generation
  - rate limit
  - timeout
  - error diagnosis
suggested_prompts:
  - "Why did my formal report generation fail?"
  - "How do I retry generating a failed formal report?"
actions:
  - open_reports
related_articles:
  - formal-report-status
  - generate-formal-report
  - formal-report-prerequisites
last_reviewed: 2026-09-05
---

## Short answer

If report generation fails, the status badge turns red and displays Failed. Common causes include temporary LLM provider rate limits, network timeouts, or missing synthesis data from the source run. You can diagnose the cause and trigger a fresh report.

## Steps

1. Locate the failed report entry in the formal reports table on the Reports screen.
2. Hover over or click the error indicator to inspect the sanitized error message.
3. Verify that the source analysis run still has intact score data and content snapshots.
4. Click Generate Formal Report again to dispatch a new generation request with the same parameters.

## What happens next?

A fresh generation task is dispatched to the background worker. Transient network or provider rate limit issues typically resolve immediately on the subsequent attempt.

## Important notes

- Failed report records remain in the table as an audit log; they do not overwrite previous successful reports.
- If the underlying analysis run was corrupt or incomplete, run a new project analysis before regenerating the report.
- Copilot cannot resolve external LLM provider outages directly, but it can confirm whether pipeline services are operational.
