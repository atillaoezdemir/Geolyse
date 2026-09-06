---
id: missing-project
version: 1
title: Locating a Missing Project
locale: en
visibility: authenticated
contexts:
  - projects
intents:
  - find missing project
  - cannot find my project
  - where did my project go
  - locate archived project
keywords:
  - missing project
  - archived project
  - status filter
  - hidden project
  - recover project
  - project search
suggested_prompts:
  - "Why is my project not showing up in the project list?"
  - "How do I find a project that was archived?"
actions:
  - open_projects
related_articles:
  - project-list-and-search
  - archive-project
last_reviewed: 2026-09-05
---

## Short answer

When a project seems missing from the catalog, it has typically been archived or filtered out by an active status selector rather than permanently deleted.

## Steps

1. Navigate to the **Projects** screen from the main navigation menu.
2. Clear any active text from the search input bar to reset the text filter.
3. Check the status filter buttons; by default, the screen often filters for **Active** projects only.
4. Select the **All** or **Archived** tab to expose projects in inactive or archived states.
5. If the project appears with an **Archived** badge, click on its row to open its dashboard.
6. Open **Project Settings** and click **Restore Project** if you wish to return it to the active catalog.

## What happens next?

Adjusting your status filter reveals all archived and inactive projects. Restoring a project instantly returns it to the default active catalog with all historical audit scores and findings intact.

## Important notes

- GEOlyse never automatically deletes projects; records persist until an administrator executes a confirmed deletion in settings.
- Deleting a benchmark cluster never deletes member projects; they remain available in the project catalog.
- Copilot has safety boundaries that prevent it from deleting projects or modifying status without administrative consent.
