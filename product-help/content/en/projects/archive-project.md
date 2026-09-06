---
id: archive-project
version: 1
title: Archiving and Restoring Projects
locale: en
visibility: authenticated
contexts:
  - projects
intents:
  - archive project
  - restore archived project
  - unarchive project
  - hide project without deleting
keywords:
  - archive project
  - restore project
  - unarchive
  - read-only
  - preserve data
  - lifecycle
suggested_prompts:
  - "How do I archive a project in GEOlyse?"
  - "How can I restore an archived project?"
actions:
  - open_project_settings
  - open_projects
related_articles:
  - project-status
  - delete-project
last_reviewed: 2026-09-05
---

## Short answer

Archiving a project moves it into a preserved, read-only state, hiding it from default listings while keeping all historical scores, page audits, and reports fully accessible.

## Steps

1. Navigate to the project you wish to archive and open **Project Settings**.
2. Scroll down to the **Project Lifecycle** or **Danger Zone** section.
3. Click the **Archive Project** button.
4. Confirm the action in the prompt dialog.
5. To restore the project later, go to **Projects**, select the **Archived** filter, open the project, and click **Restore Project** in settings.

## What happens next?

The project is labeled as Archived. It will not execute scheduled audits and is excluded from active benchmark comparisons, but all findings and historical runs remain safely stored and readable.

## Important notes

- Archiving is completely reversible and does not delete any underlying crawl data or reports.
- Always prefer archiving over deletion when you need to preserve institutional compliance records.
- Copilot cannot delete or archive projects on its own without direct administrative confirmation.
