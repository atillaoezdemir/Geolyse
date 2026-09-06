---
id: dismiss-task
version: 1
title: Dismissing Non-Applicable Recommendations
locale: en
visibility: authenticated
contexts:
  - recommendations
  - tasks
  - projects
intents:
  - dismiss recommendation
  - ignore recommendation
  - remove task from queue
  - waive non applicable finding
keywords:
  - dismiss
  - waive
  - ignore
  - non-applicable
  - resolved archive
  - filter queue
suggested_prompts:
  - "When should I dismiss a recommendation?"
  - "How do I remove a recommendation without fixing it?"
  - "Can I restore a dismissed recommendation later?"
actions:
  - open_recommendations
related_articles:
  - recommendation-status
  - reopen-task
  - recommendations-overview
last_reviewed: 2026-09-05
---

## Short answer

Dismissing a recommendation allows you to intentionally waive a suggestion that does not apply to your institutional context, removing it from your active queue while preserving it in the Resolved Archive for future reference.

## Steps

1. Open your project dashboard and navigate to the **Recommendations panel**.
2. Locate the recommendation card you wish to dismiss.
3. Click the **Dismiss** button (ban icon) on the card.
4. Review the confirmation dialog that explains the task will be archived and can be reopened at any time.
5. Click **Dismiss Recommendation** in the modal to confirm the action.

## What happens next?

The recommendation is marked as Dismissed, disappears from the active view, and is cataloged under the Resolved Archive tab.

## Important notes

- Dismissing an item prevents queue clutter when an LLM suggestion conflicts with university brand standards or legal constraints.
- Dismissed items do not contribute to your GEO Score calculation as resolved; unresolved deficits continue to affect criteria scores until the underlying issue is fixed.
- If you change your mind, any dismissed item can be restored to the active queue using the Reopen button.
