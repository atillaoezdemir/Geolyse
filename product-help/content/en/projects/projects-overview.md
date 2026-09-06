---
id: projects-overview
version: 1
title: Projects Overview and Catalog
locale: en
visibility: authenticated
contexts:
  - global
  - projects
intents:
  - view projects
  - manage project catalog
  - browse websites in geolyse
  - access all projects
keywords:
  - projects overview
  - catalog
  - websites
  - active projects
  - project list
  - audit properties
suggested_prompts:
  - "Where can I see all my configured projects in GEOlyse?"
  - "How is the projects catalog organized?"
actions:
  - open_projects
  - open_create_project
related_articles:
  - create-project
  - project-list-and-search
last_reviewed: 2026-09-05
---

## Short answer

The Projects catalog serves as the central directory for every website configured in GEOlyse, displaying real-time status badges, latest GEO scores, and direct entry points for auditing.

## Steps

1. Select **Projects** from the main sidebar navigation.
2. Review the aggregated catalog view showing all registered website properties as cards or table rows.
3. Use the status filter controls to toggle between Active, Inactive, and Archived projects.
4. Click on any project card or row to enter its dedicated Project Overview dashboard.
5. Click the **Create Project** button in the header whenever you need to register a new website for evaluation.

## What happens next?

Selecting a project opens its comprehensive workspace containing GEO score radar charts, crawl history, and actionable recommendations. If you choose to create a new project, you will be directed to the setup form to enter a canonical root URL and baseline crawl parameters.

## Important notes

- Every project represents an independent web property evaluated against the six canonical criteria.
- In GEOlyse's single-admin architecture, all configured projects are centrally managed without multi-tenant workspace fragmentation.
- Deleting a benchmark cluster never deletes its member projects; all project records remain intact in the catalog.
