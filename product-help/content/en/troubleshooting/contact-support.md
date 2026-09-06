---
id: contact-support
version: 1
title: Escalating Technical Issues and Contacting Support
locale: en
visibility: authenticated
contexts:
  - global
  - account
intents:
  - contact support
  - escalate technical issue
  - report bug
  - get platform help
keywords:
  - support
  - escalation
  - bug report
  - run id
  - logs
  - system administrator
suggested_prompts:
  - "How do I escalate an unresolvable error to platform support?"
  - "What information should I gather before contacting support?"
actions:
  - contact_support
  - open_history
related_articles:
  - analysis-failed
  - login-problem
  - slow-analysis
last_reviewed: 2026-09-05
---

## Short answer
If you encounter persistent pipeline crashes, database anomalies, or infrastructure failures that cannot be resolved through documentation, escalate the incident to your designated system administrator with diagnostic evidence.

## Steps
1. Navigate to the affected screen (such as Analysis History or AI Pipeline Admin).
2. Copy the relevant Pipeline Run UUID or error code displayed in the interface.
3. Take a clear screenshot of any error modals, red status badges, or console traces.
4. Note your active browser version and the exact steps required to reproduce the behavior.
5. Reach out to your institutional IT administrator or support contact using your organization's designated support ticketing channel.
6. Provide the run UUID and diagnostic details in your report.

## What happens next?
The system administrator inspects server-side container logs, database migration tables, and Prefect worker queues to isolate and remediate the underlying technical fault.

## Important notes
Always include the Pipeline Run UUID when reporting audit issues. UUIDs allow administrators to query granular backend execution traces instantly without guessing which project or run encountered the exception.
