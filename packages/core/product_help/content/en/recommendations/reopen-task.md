---
id: reopen-task
version: 1
title: Reopening Completed or Dismissed Tasks
locale: en
visibility: authenticated
contexts:
  - recommendations
  - tasks
  - projects
intents:
  - reopen recommendation
  - restore dismissed task
  - reactivate completed task
  - unarchive recommendation
keywords:
  - reopen
  - restore
  - reactivate
  - resolved archive
  - unarchive
  - task workflow
suggested_prompts:
  - "How do I reopen a recommendation I marked as done?"
  - "Can I restore an accidentally dismissed recommendation?"
  - "Where do I find previously resolved tasks?"
actions:
  - open_recommendations
related_articles:
  - mark-task-done
  - dismiss-task
  - recommendation-status
last_reviewed: 2026-09-05
---

## Short answer

You can reopen any previously completed or dismissed recommendation at any time by navigating to the Resolved Archive tab and selecting Reopen Task, returning the item to your active Open queue.

## Steps

1. In your project, go to the **Recommendations panel**.
2. Click on the **Resolved Archive** tab located at the top of the recommendation list.
3. Locate the completed or dismissed task you want to reactivate using search or filters.
4. Click the **Reopen Task** button (counter-clockwise arrow icon) on the recommendation item.
5. Return to the **All** or **Needs Attention** tab to confirm that the task is once again active.

## What happens next?

The recommendation status immediately reverts from Done or Dismissed back to Open, and your project resolution rate recalculates accordingly.

## Important notes

- Reopening tasks is useful when content regressions occur after a CMS update or when a previously dismissed finding becomes actionable.
- Reopening a task does not alter historical pipeline run data; it only affects the active task management queue.
- Active tasks reopened in this manner will be prioritized during subsequent editorial review cycles.
