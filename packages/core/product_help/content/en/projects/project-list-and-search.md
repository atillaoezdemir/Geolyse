---
id: project-list-and-search
version: 1
title: Searching and Filtering Projects
locale: en
visibility: authenticated
contexts:
  - global
  - projects
intents:
  - search projects
  - filter project list
  - find project in catalog
  - sort projects by score
keywords:
  - project search
  - filter projects
  - status filter
  - sort projects
  - catalog search
  - search bar
suggested_prompts:
  - "How can I quickly find a specific project in the catalog?"
  - "How do I filter projects by active, inactive, or archived status?"
actions:
  - open_projects
related_articles:
  - projects-overview
  - missing-project
last_reviewed: 2026-09-05
---

## Short answer

The Projects screen includes real-time search across project names and domains, paired with status filters to instantly isolate Active, Inactive, or Archived properties.

## Steps

1. Open the **Projects** view from the primary sidebar navigation.
2. Locate the search bar positioned above the project table or grid.
3. Enter any part of the project name or root domain to filter matching records dynamically.
4. Use the status tabs or filter dropdown to switch between **All**, **Active**, **Inactive**, and **Archived** projects.
5. Click any column header to sort projects alphabetically, by latest GEO score, or by recent audit date.

## What happens next?

The catalog updates instantaneously to display only projects matching your combined search terms and status criteria. Selecting any matching row takes you directly to that project's overview dashboard.

## Important notes

- The search query matches both the user-facing project name and the underlying root domain string.
- If a project does not appear in your search results, verify that your status filter is not currently set to Active only.
- In GEOlyse's single-admin architecture, all existing projects across the platform are searchable in this unified view.
