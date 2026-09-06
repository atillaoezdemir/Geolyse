---
id: confirm-or-cancel-action
version: 1
title: Confirming or Cancelling Pending Copilot Actions
locale: en
visibility: authenticated
contexts:
  - project
  - copilot
intents:
  - confirm copilot action
  - cancel pending action
  - approve analysis start
  - dismiss action proposal
keywords:
  - confirm
  - cancel
  - pending action
  - card
  - approval
  - execution
suggested_prompts:
  - "How do I confirm or cancel an action proposed by Copilot?"
  - "What happens if I cancel a pending action card?"
actions:
  - open_history
  - open_dashboard
related_articles:
  - pending-actions
  - navigation-actions
  - active-pipeline-run
last_reviewed: 2026-09-05
---

## Short answer
The two-step confirmation flow protects your projects against accidental changes. You must deliberately click the Confirm button to execute a proposed operation or the Cancel button to discard it.

## Steps
1. Inspect the Pending Action card displayed in your conversation drawer.
2. Verify the action summary, target project name, and proposed status changes.
3. To proceed, click the green Confirm button; the system locks the card and transmits the mutation request to the server.
4. To reject the proposal, click the grey Cancel button; the card marks itself as Cancelled immediately.
5. Review Copilot's follow-up message acknowledging your decision.

## What happens next?
If confirmed, the action executes against the platform API, and the card updates with a completion timestamp and execution link. If cancelled, no database records are modified, and the pending token is invalidated.

## Important notes
Once confirmed and dispatched to the backend, actions cannot be reversed through the chat card. For example, if a pipeline run is started, cancelling it requires using the standard pipeline cancellation control in Analysis History.
