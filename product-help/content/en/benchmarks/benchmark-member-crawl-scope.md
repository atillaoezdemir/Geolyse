---
id: benchmark-member-crawl-scope
version: 1
title: Configuring Member Crawl Scopes
locale: en
visibility: authenticated
contexts:
  - benchmarks
intents:
  - set member crawl scope
  - path prefix override for benchmark
  - scope university faculty crawl
  - benchmark path filters
keywords:
  - crawl scope
  - path prefixes
  - faculty subpath
  - allowed hosts
  - comparative baseline
  - member isolation
suggested_prompts:
  - "Why should I limit a benchmark member's crawl scope to a faculty path?"
  - "How do I set include path prefixes for a benchmark member?"
actions:
  - open_benchmarks
related_articles:
  - benchmark-member-settings
  - benchmark-member-limits
  - trigger-benchmark-analysis
last_reviewed: 2026-09-05
---

## Short answer

Configuring member crawl scopes restricts the crawler to specific faculty or department directories (e.g., `/fakultaeten/in/`). This ensures balanced, faculty-level comparisons without crawling unrelated university portals, cafeterias, or administration.

## Steps

1. Navigate to Cluster Settings for your benchmark.
2. Click Edit Member Config for the target university.
3. Under Include Path Prefixes, enter specific department subpaths (e.g., `/informatik/`, `/cit/studium/`).
4. Under Exclude Path Prefixes, add paths to skip, such as news archives, events, or intranet directories.
5. Save the configuration to apply the scope.

## What happens next?

During benchmark crawls, the crawler only discovers and evaluates URLs matching the configured path prefixes. Scores reflect true faculty and study program capabilities rather than general institutional web volume.

## Important notes

- Large universities often host multiple faculties on one domain; path prefixing isolates the exact subject of study.
- Include prefixes accept leading slashes, such as `/studiengaenge/` or `/fakultaet-07/`.
- Path scopes configured inside a benchmark never alter the project's default root crawl configuration.
