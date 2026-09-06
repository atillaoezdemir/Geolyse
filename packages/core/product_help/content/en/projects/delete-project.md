---
id: delete-project
version: 1
title: Permanently Deleting a Project
locale: en
visibility: authenticated
contexts:
  - projects
intents:
  - delete project
  - permanently remove project
  - erase website project
  - cascade delete project data
keywords:
  - delete project
  - permanent deletion
  - cascade delete
  - danger zone
  - data erasure
  - irreversible
suggested_prompts:
  - "How do I permanently delete a project and all its data?"
  - "What happens to crawl history when a project is deleted?"
actions:
  - open_project_settings
  - open_projects
related_articles:
  - archive-project
  - project-status
last_reviewed: 2026-09-05
---

## Short answer

Deleting a project permanently erases the project record, crawl scope definitions, page findings, PDF snapshots, score histories, and generated reports from the database.

## Steps

1. Open the project you intend to delete and navigate to the **Settings** tab.
2. Scroll to the **Danger Zone** located at the bottom of the settings screen.
3. Click the **Delete Project** button.
4. Read the warning prompt carefully and type the exact project name to confirm deletion.
5. Click **Permanently Delete** to finalize the operation.

## What happens next?

GEOlyse executes a cascading database deletion, removing all associated URLs, content snapshots, evaluation records, and task recommendations. You are redirected to the Projects catalog.

## Important notes

- Project deletion is irreversible and cannot be undone; consider archiving if you may need historical data.
- Copilot has hardcoded safety boundaries and will refuse requests to delete projects.
- Deleting a benchmark cluster never deletes its member projects, but deleting a project removes it from all associated benchmark clusters.
