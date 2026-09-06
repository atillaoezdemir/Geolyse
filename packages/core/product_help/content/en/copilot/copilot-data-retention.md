---
id: copilot-data-retention
version: 1
title: Copilot Data Retention and Privacy Policies
locale: en
visibility: authenticated
contexts:
  - global
  - copilot
intents:
  - copilot data retention
  - copilot privacy policy
  - how long are chats stored
  - automatic chat cleanup
keywords:
  - retention
  - privacy
  - cleanup
  - data lifecycle
  - security
  - single-admin
suggested_prompts:
  - "How long are Copilot conversations retained in the database?"
  - "Is my conversation data shared with third-party models?"
actions:
  - open_dashboard
  - open_account
related_articles:
  - copilot-conversation-history
  - delete-conversation
  - admin-safety
last_reviewed: 2026-09-05
---

## Short answer
Copilot conversation data is governed by automated retention policies. Background cleanup flows periodically purge aged chat sessions while preserving essential project audit metrics, findings, and formal reports.

## Steps
1. Review your installation's data retention settings under Account or Admin documentation.
2. Routine conversations are stored locally in the database during active project auditing periods.
3. Automated Prefect retention flows periodically identify and purge expired conversation sessions based on configured limits.
4. If you wish to delete sensitive discussions immediately, use the manual delete button in Conversation History.
5. Confirm that project scorecards, criteria quotes, and formal reports remain preserved after cleanup.

## What happens next?
When the retention period elapses, background jobs delete old Copilot messages and action tokens without interrupting active platform users or ongoing pipeline audits.

## Important notes
Copilot queries and chat sessions are stored exclusively within your secure deployment instance. Prompts are never used to train external public foundation models or shared with unauthorized third parties, respecting academic and enterprise privacy standards.
