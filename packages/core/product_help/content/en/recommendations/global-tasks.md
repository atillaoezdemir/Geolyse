---
id: global-tasks
version: 1
title: Managing Tasks Across Multiple Projects
locale: en
visibility: authenticated
contexts:
  - tasks
  - global
  - recommendations
intents:
  - manage global tasks
  - tasks across projects
  - centralized task backlog
  - view all open recommendations
keywords:
  - global tasks
  - cross-project
  - backlog
  - portfolio
  - multi-project
  - centralized management
suggested_prompts:
  - "Where can I see tasks across all my projects?"
  - "How does the global Tasks screen work?"
  - "Can I filter tasks by project in the centralized view?"
actions:
  - open_tasks
  - open_recommendations
related_articles:
  - recommendations-overview
  - sorting-and-filtering
  - recommendation-status
last_reviewed: 2026-09-05
---

## Short answer

The Global Tasks screen aggregates recommendations across all projects in your GEOlyse instance into a single, centralized backlog, allowing administrators to triage and monitor optimization efforts across the entire institution.

## Steps

1. Click **Tasks** in the top-level main sidebar navigation.
2. View cross-project summary metrics: total active projects, combined open recommendations, and portfolio-wide resolution rates.
3. Use the **Project dropdown filter** to focus on a specific university domain or view all projects collectively.
4. Filter by priority to identify High Priority blockers spanning multiple academic faculties or departments.
5. Click on any task item to navigate directly to its detailed page view within the associated project workspace.

## What happens next?

Managing tasks globally ensures institutional consistency, prevents duplicate editorial effort, and helps central teams allocate resources where GEO deficits are most acute.

## Important notes

- Under GEOlyse's single-admin architecture, all configured projects are visible to the administrator in this unified backlog.
- Status updates (Done or Dismissed) performed in Global Tasks synchronize immediately with the respective project recommendations view.
- Global task counts update whenever individual project pipelines complete fresh analysis runs.
