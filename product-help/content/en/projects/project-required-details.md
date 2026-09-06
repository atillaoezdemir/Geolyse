---
id: project-required-details
version: 1
title: Required Project Details
locale: en
visibility: authenticated
contexts:
  - projects
intents:
  - project required fields
  - mandatory project details
  - what inputs are needed for a project
  - required project setup
keywords:
  - required details
  - mandatory fields
  - project name
  - root url
  - canonical domain
  - setup requirements
suggested_prompts:
  - "What fields are mandatory when creating a project in GEOlyse?"
  - "Can I modify required project details later?"
actions:
  - open_create_project
  - open_project_settings
related_articles:
  - create-project
  - url-validation
last_reviewed: 2026-09-05
---

## Short answer

Every GEOlyse project requires exactly two mandatory fields during setup: a unique Project Name and a valid, canonical Root URL. All other crawl settings are optional.

## Steps

1. Open the project creation screen or navigate to Project Settings for an existing project.
2. In the **Project Name** input field, enter a descriptive title between 3 and 100 characters.
3. In the **Root URL** field, supply the fully qualified domain address beginning with http:// or https://.
4. Verify that the URL specifies a valid hostname without trailing path segments or query parameters.
5. Review optional parameters like crawl depth or allowed subdomains before saving.
6. Click **Save** or **Create Project** to store the validated project details.

## What happens next?

The platform verifies field constraints and persists the project record in the database. You can proceed directly to the project dashboard or adjust additional crawl limits before launching audits.

## Important notes

- The Project Name and Root URL anchor all reporting breadcrumbs, benchmark comparisons, and crawler traversal.
- You can edit the project name at any time in Project Settings without impacting historical crawl scores.
- Changing the root URL of an existing project will alter the crawl boundary for future runs.
