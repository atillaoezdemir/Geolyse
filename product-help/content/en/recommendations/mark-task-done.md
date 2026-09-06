---
id: mark-task-done
version: 1
title: Marking Recommendations and Tasks as Done
locale: en
visibility: authenticated
contexts:
  - recommendations
  - tasks
  - projects
intents:
  - mark task done
  - complete recommendation
  - how to mark task resolved
  - track resolution progress
keywords:
  - mark done
  - completed
  - task resolution
  - resolution rate
  - progress tracking
  - resolved archive
suggested_prompts:
  - "How do I mark a recommendation as completed?"
  - "What happens to my resolution rate when I mark a task done?"
  - "Does marking a task done immediately update my score?"
actions:
  - open_recommendations
related_articles:
  - recommendation-status
  - reopen-task
  - reanalyze-after-fix
last_reviewed: 2026-09-05
---

## Short answer

Marking a recommendation as Done records that you have implemented the requested content or structural change in your source CMS, immediately updating your project resolution rate and transferring the task to the Resolved Archive.

## Steps

1. Navigate to the **Recommendations panel** for your project.
2. Locate the specific page accordion and find the target recommendation item.
3. Verify that the requested remediation (such as adding dates, schema, or missing syllabus details) is published on your live website.
4. Click the **Mark as Done** button (check icon) located on the right side of the recommendation card.
5. Observe the immediate increment in your project's **Resolution Rate** progress bar.

## What happens next?

The task transitions from Open to Done and moves from the active list into the **Resolved Archive** tab. A banner confirms the update.

## Important notes

- Marking a task as Done is a local workflow action; it does not automatically re-crawl or re-score your website.
- To verify your changes and officially increase your GEO Score, trigger a page re-analysis or a full project pipeline run.
- If an analysis run detects that the underlying deficiency persists, the task will be flagged during subsequent synthesis.
