---
id: create-project
version: 1
title: Creating a New Project
locale: en
visibility: authenticated
contexts:
  - global
  - projects
intents:
  - create project
  - add new website
  - start website audit
  - register domain
keywords:
  - create project
  - new project
  - register website
  - domain setup
  - root url
  - audit setup
suggested_prompts:
  - "How do I create a new project in GEOlyse?"
  - "What information is needed to start a website audit?"
actions:
  - open_create_project
  - open_projects
related_articles:
  - project-required-details
  - url-validation
last_reviewed: 2026-09-05
---

## Short answer

Creating a new project registers a website property in GEOlyse, validates its canonical root URL, and prepares the platform to run automated Generative Engine Optimization audits.

## Steps

1. Navigate to the Projects catalog from the primary sidebar navigation.
2. Click the **Create Project** button located in the top action bar.
3. Enter a distinctive project name representing the organization or website.
4. Provide the canonical root URL starting with http:// or https://.
5. Optionally configure initial crawl scope parameters such as maximum pages or path filters.
6. Click **Create Project** to save the record and establish the project.

## What happens next?

GEOlyse creates the project record with an Active status and opens the Project Overview dashboard. From this dashboard, you can trigger an initial pipeline run to execute URL discovery, content extraction, PDF processing, and multi-criteria AI evaluation.

## Important notes

- The root URL must point to a publicly accessible HTTP or HTTPS domain without file extensions or query parameters.
- Under GEOlyse's single-admin architecture, all created projects are immediately available to the administrator.
- Copilot can assist you in reviewing required project settings but cannot create or delete projects autonomously.
