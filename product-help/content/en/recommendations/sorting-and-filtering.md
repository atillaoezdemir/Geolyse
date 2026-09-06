---
id: sorting-and-filtering
version: 1
title: Sorting and Filtering Recommendations
locale: en
visibility: authenticated
contexts:
  - recommendations
  - tasks
  - projects
intents:
  - sort recommendations
  - filter recommendations
  - search recommendation tasks
  - find specific findings
keywords:
  - sorting
  - filtering
  - search
  - priority filter
  - category filter
  - quick tabs
suggested_prompts:
  - "How do I filter recommendations by priority?"
  - "Can I search for tasks related to a specific URL?"
  - "What sorting options are available in the task list?"
actions:
  - open_recommendations
  - open_tasks
related_articles:
  - global-tasks
  - recommendation-priority
  - recommendation-status
last_reviewed: 2026-09-05
---

## Short answer

The Recommendations panel offers comprehensive sorting, quick-tab filtering, priority selection, and live text search to help you isolate specific URLs, critical issues, and high-impact quick wins instantly.

## Steps

1. Open the **Recommendations panel** in your project workspace.
2. Click any **Quick Tab** at the top: All Pages, Quick Wins & High Priority, Needs Attention, Needs Verification, or Resolved Archive.
3. Use the **Priority dropdown** to filter recommendations by High, Medium, or Low severity.
4. Type in the **Search field** to filter pages by URL substring, page title, or task description keywords.
5. Use the **Sort dropdown** to arrange items by Highest Priority, Most Recommendations, Newest Analysis, or Page Title.

## What happens next?

The page list refreshes dynamically based on your criteria, allowing you to focus your immediate sprint on the exact subset of findings you need to address.

## Important notes

- Quick Wins isolates pages that possess open High Priority tasks with high estimated score recovery potential.
- Text search searches across both URL paths and the diagnostic rationale text of all associated recommendations.
- Filter selections reset upon page reload unless saved in browser state or navigation parameters.
