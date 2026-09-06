---
id: admin-safety
version: 1
title: Administrative Safety and Operational Boundaries
locale: en
visibility: authenticated
contexts:
  - global
  - admin
intents:
  - admin safety rules
  - immutable audit logs
  - prompt change caution
  - admin security boundaries
keywords:
  - admin safety
  - security
  - immutable logs
  - single-admin
  - operational boundaries
suggested_prompts:
  - "What safety guidelines should administrators follow?"
  - "Do prompt changes affect previous audit results?"
actions:
  - open_ai_pipeline_admin
  - open_account
related_articles:
  - ai-pipeline-prompts
  - analysis-limits
  - permission-problem
last_reviewed: 2026-09-05
---

## Short answer
GEOlyse enforces strict administrative safety boundaries: pipeline prompt modifications apply solely to future analyses, historical run records remain immutable, and access is protected by a single-admin authentication model.

## Steps
1. Before modifying prompt templates or scoring criteria, test alterations in the Site Fetch sandbox.
2. Review current pipeline limits and worker allocations before adjusting concurrency settings.
3. Manage administrator credentials exclusively through secure password managers.
4. Regularly inspect audit logs in Analysis History to monitor pipeline stability.
5. If administrative access needs revocation, sign out to immediately invalidate active JWT session tokens.

## What happens next?
The platform enforces operational constraints at the API level. Completed audits, historical GEO score charts, and formal reports cannot be modified or overwritten by administrative configuration changes.

## Important notes
GEOlyse uses a single-admin architecture without multi-tenant workspaces. Any administrative modification directly affects all projects across the platform. Never share administrative credentials or leave unattended sessions active on shared computers.
