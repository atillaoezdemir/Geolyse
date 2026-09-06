---
id: pending-actions
version: 1
title: Understanding Copilot Pending Actions
locale: en
visibility: authenticated
contexts:
  - project
  - copilot
intents:
  - copilot pending actions
  - execute action from chat
  - action approval flow
  - propose analysis run
keywords:
  - pending actions
  - confirmation
  - start analysis
  - update task
  - formal report
  - proposals
suggested_prompts:
  - "What are pending actions in Copilot?"
  - "Which actions can Copilot propose and execute?"
actions:
  - open_history
  - open_dashboard
related_articles:
  - confirm-or-cancel-action
  - copilot-limitations
  - active-pipeline-run
last_reviewed: 2026-09-05
---

## Short answer
When you ask Copilot to make changes—such as starting an analysis or updating a recommendation status—it prepares a structured Pending Action card requiring your explicit interactive confirmation before executing.

## Steps
1. Request an operational task in the chat (for example, "Re-run analysis for this project" or "Mark task 5 as done").
2. Copilot verifies prerequisites and generates a Pending Action card in the conversation thread.
3. Review the card details, which specify the exact action type, project ID, and parameter values.
4. Click Confirm to execute the operation, or click Cancel to discard it.
5. Watch the action status indicator update live in the chat card.

## What happens next?
Upon confirmation, the backend API executes the request (such as dispatching a Prefect workflow) and posts a follow-up status update with deep links to track progress.

## Important notes
Permitted pending actions include: starting, re-running, or cancelling analyses; setting project status; updating recommendation task status; and generating formal reports. Destructive operations like project deletion or password resets cannot be proposed as pending actions.
