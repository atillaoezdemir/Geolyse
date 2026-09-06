---
id: project-not-visible
version: 1
title: Locating Missing Projects Hidden by Filters
locale: en
visibility: authenticated
contexts:
  - global
  - projects
intents:
  - project not visible
  - cannot find project
  - missing project in list
  - hidden project filter
keywords:
  - missing project
  - filter
  - archived
  - inactive
  - search
  - visibility
suggested_prompts:
  - "Why is my project not showing in the Projects catalog?"
  - "How do I find archived or inactive projects?"
actions:
  - open_projects
related_articles:
  - benchmark-not-loading
  - permission-problem
  - login-problem
last_reviewed: 2026-09-05
---

## Short answer
Projects disappear from the primary catalog view when status filters (such as Active, Inactive, or Archived) exclude them, or when an active text search query does not match the project name or domain.

## Steps
1. Navigate to the Projects catalog from the main sidebar.
2. Examine the status filter chips located above the project list (All, Active, Inactive, Archived).
3. If the filter is set to Active, click on All or Archived to reveal projects that were previously archived or deactivated.
4. Clear any text entered in the search bar to ensure results are not constrained by keyword matching.
5. If the project was archived, open its settings and change the status back to Active to restore it to the main view.

## What happens next?
Selecting the All filter chip resets catalog constraints and renders the complete database inventory of your projects, including their current lifecycle status badges.

## Important notes
In GEOlyse, projects are only permanently removed if an administrator explicitly clicked Delete Project in settings. If you cannot find a project after clearing all filters and search queries, verify you are logged into the correct administrative deployment.
