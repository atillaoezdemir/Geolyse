---
id: remove-url-from-project-scope
version: 1
title: Removing URLs from Project Scope
locale: en
visibility: authenticated
contexts:
  - urls
  - projects
intents:
  - remove url from scope
  - exclude url from crawl
  - skip page in audit
  - ignore url during analysis
keywords:
  - remove url
  - exclude url
  - scope filtering
  - skip page
  - crawler exclusion
  - scope management
suggested_prompts:
  - "How do I exclude an unwanted URL from future crawl runs?"
  - "Does removing a URL from scope delete my project?"
actions:
  - open_project_settings
related_articles:
  - restore-excluded-url
  - exclude-path-prefixes
last_reviewed: 2026-09-05
---

## Short answer

You can exclude unwanted URLs from future audit runs in Project Settings, preventing the crawler from fetching irrelevant landing pages, legal disclaimers, or duplicate content.

## Steps

1. Open your project and select **Settings**, then go to **Crawl Scope**.
2. Locate the URL you wish to remove within the Discovered URLs or Included URLs table.
3. Click the **Exclude** action button or remove icon next to the URL entry.
4. Verify that the URL status transitions to **Excluded**.
5. Alternatively, paste the exact URL into the manual exclusion input box and click **Save**.

## What happens next?

During subsequent pipeline runs, the crawler checks discovered links against the exclusion list and skips fetching or evaluating those addresses, preserving URL budget and analysis speed.

## Important notes

- Excluding a URL NEVER deletes your project, historical runs, or other project findings.
- Exclusions only impact future pipeline executions and can be reversed at any time.
- If you wish to exclude an entire directory of pages, consider using path prefix exclusions instead.
