---
id: project-status
version: 1
title: Project Lifecycle Statuses
locale: en
visibility: authenticated
contexts:
  - projects
intents:
  - understand project status
  - active inactive archived project
  - change project state
  - project lifecycle meaning
keywords:
  - project status
  - active
  - inactive
  - archived
  - lifecycle
  - operational state
suggested_prompts:
  - "What does my project status mean?"
  - "What is the difference between Active, Inactive, and Archived projects?"
actions:
  - open_project_settings
  - open_projects
related_articles:
  - archive-project
  - project-status-vs-analysis-status
last_reviewed: 2026-09-05
---

## Short answer

A project has one of three distinct lifecycle states: Active, Inactive, or Archived. These states dictate audit eligibility and visibility in the catalog.

## Steps

1. Navigate to **Projects** and select the project to inspect its current status badge.
2. Open **Project Settings** and scroll to the **Project Lifecycle** section.
3. Review the current status: **Active** allows scheduling and runs, **Inactive** pauses analysis, and **Archived** places the project into read-only cold storage.
4. Select a new status from the dropdown controls or click the designated transition button.
5. Confirm the status change to apply it.

## What happens next?

Active projects can initiate pipeline runs at any time. Inactive projects maintain their dashboards and data but reject new audit triggers. Archived projects are hidden from default views and protected against modifications.

## Important notes

- Project status is completely separate from pipeline run status (such as Queued, Running, Completed, or Failed).
- Changing status to Inactive or Archived never deletes historical data, page evaluations, or formal reports.
- You can restore an Archived or Inactive project to Active status whenever auditing needs resume.
