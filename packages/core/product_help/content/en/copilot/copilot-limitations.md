---
id: copilot-limitations
version: 1
title: Copilot Safety Guardrails and Prohibited Operations
locale: en
visibility: authenticated
contexts:
  - global
  - copilot
intents:
  - copilot limitations
  - what copilot cannot do
  - prohibited copilot actions
  - copilot security boundaries
keywords:
  - limitations
  - guardrails
  - prohibited
  - security boundaries
  - safety
  - forbidden actions
suggested_prompts:
  - "What actions is Copilot prohibited from performing?"
  - "Can Copilot delete a project or reset passwords?"
actions:
  - open_account
  - open_dashboard
related_articles:
  - pending-actions
  - copilot-overview
  - permission-problem
last_reviewed: 2026-09-05
---

## Short answer
Copilot operates under strict safety guardrails. It cannot delete projects, change passwords, expose API secrets or environment variables, modify crawler limits directly, or access projects outside your deployment.

## Steps
1. Request an action via Copilot.
2. If the request involves a permitted workflow (such as starting a run or updating a task), Copilot drafts a Pending Action card.
3. If you ask Copilot to delete a project, it politely declines and directs you to Project Settings.
4. If you ask Copilot to change administrator credentials, it instructs you to visit Account Profile.
5. If you ask Copilot to expose system secrets or environment tokens, it refuses on security grounds.

## What happens next?
When a prohibited action is requested, Copilot intercepts the request before dispatching any API calls, providing clear guidance on how to perform the operation manually if authorized.

## Important notes
These restrictions are enforced at the API layer, meaning prompt injection or creative phrasing cannot bypass them. Destructive operations always require direct administrative interaction on dedicated platform screens.
