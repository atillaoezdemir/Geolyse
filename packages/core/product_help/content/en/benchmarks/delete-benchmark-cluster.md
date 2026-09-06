---
id: delete-benchmark-cluster
version: 1
title: Deleting a Benchmark Cluster
locale: en
visibility: authenticated
contexts:
  - benchmarks
intents:
  - delete benchmark cluster
  - remove cluster
  - destroy benchmark grouping
  - delete benchmark without losing projects
keywords:
  - delete cluster
  - cluster grouping
  - member projects preserved
  - data safety
  - no project deletion
  - cluster removal
suggested_prompts:
  - "What happens to member projects when I delete a benchmark cluster?"
  - "How do I safely delete a benchmark cluster?"
actions:
  - open_benchmarks
related_articles:
  - benchmark-settings
  - benchmark-cluster
  - remove-project-from-benchmark
last_reviewed: 2026-09-05
---

## Short answer

Deleting a benchmark cluster deletes ONLY the comparative cluster grouping and its membership records. It NEVER deletes member projects, crawled pages, or historical audit runs. All member projects remain fully preserved.

## Steps

1. Open the benchmark cluster you want to delete and navigate to Settings.
2. Scroll down to the Danger Zone section at the bottom of the page.
3. Click Delete Benchmark Cluster.
4. Type the cluster name into the confirmation field to verify your intent.
5. Confirm deletion by clicking Delete Cluster.

## What happens next?

The cluster grouping, its peer rankings, and custom membership overrides are removed from the database. You are redirected to the Benchmarks overview screen.

## Important notes

- CRITICAL INVARIANT: Deleting a benchmark cluster NEVER deletes member projects, website URLs, or analysis history.
- All universities and projects that belonged to the cluster remain completely accessible under the main Projects screen.
- Copilot is strictly forbidden from deleting benchmark clusters or projects; deletions must be performed manually in settings.
