---
id: include-path-prefixes
version: 1
title: Including Path Prefixes
locale: en
visibility: authenticated
contexts:
  - urls
  - projects
intents:
  - include path prefixes
  - restrict crawl to directory
  - target specific folder
  - whitelist url paths
keywords:
  - include prefix
  - path filter
  - whitelist paths
  - directory crawl
  - targeted audit
  - path rules
suggested_prompts:
  - "How do I restrict my audit to specific sections like /study-programs?"
  - "Can I use path prefixes to focus the crawler on key directory trees?"
actions:
  - open_project_settings
related_articles:
  - exclude-path-prefixes
  - url-scope-overview
last_reviewed: 2026-09-05
---

## Short answer

Including path prefixes restricts GEOlyse's crawler to only process URLs matching specified directory subpaths, enabling highly targeted audits of core website sections.

## Steps

1. Open Project Settings and scroll to the **Crawl Scope** section.
2. Locate the **Include Path Prefixes** configuration field.
3. Enter the relative directory path you wish to audit, such as `/study-programs` or `/faculty/research/`.
4. Enter multiple prefixes on separate lines to target several distinct sections.
5. Click **Save Changes** to commit your path whitelist.

## What happens next?

During URL discovery, the crawler evaluates every candidate link. Any link whose path does not start with one of the configured inclusion prefixes is automatically discarded.

## Important notes

- If no inclusion prefixes are specified, GEOlyse crawls all reachable paths across the allowed hostnames.
- Path prefixes must start with a leading forward slash (`/`) to match directory structures accurately.
- Using path inclusions never deletes previously analyzed pages or historical audit reports.
