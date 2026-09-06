---
id: recommendation-status
version: 1
title: Recommendation Lifecycle and Workflow Statuses
locale: en
visibility: authenticated
contexts:
  - recommendations
  - tasks
  - projects
intents:
  - recommendation statuses
  - task workflow states
  - difference between done and dismissed
  - manage recommendation lifecycle
keywords:
  - status
  - open
  - done
  - dismissed
  - lifecycle
  - workflow
suggested_prompts:
  - "What is the difference between Done and Dismissed?"
  - "Which statuses are available for recommendations?"
  - "Where can I find resolved or dismissed tasks?"
actions:
  - open_recommendations
  - open_tasks
related_articles:
  - mark-task-done
  - dismiss-task
  - reopen-task
last_reviewed: 2026-09-05
---

## Short answer

Every recommendation progresses through three distinct workflow statuses: **Open** (active task requiring attention), **Done** (marked resolved after applying fixes), and **Dismissed** (intentionally waived as non-applicable).

## Steps

1. In the **Recommendations panel**, inspect the status badge on each recommendation card.
2. Work on **Open** tasks by implementing the suggested changes in your website's content management system.
3. Click **Mark as Done** once you have deployed the remediation to mark the task completed.
4. Click **Dismiss** if a suggestion contradicts deliberate institutional editorial guidelines or architectural constraints.
5. Switch to the **Resolved Archive** tab to review all tasks previously marked Done or Dismissed.

## What happens next?

Marking tasks as Done updates your project resolution rate metric and shifts items into the archive, keeping your team focused exclusively on unresolved findings.

## Important notes

- Marking a task as Done documents team progress, but the underlying GEO Score updates only when a subsequent pipeline run confirms the fix.
- Dismissing an item requires confirmation in a modal dialog and documents that the finding was deliberately rejected.
- You can reopen both Done and Dismissed tasks at any time from the Resolved Archive tab.
