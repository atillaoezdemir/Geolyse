---
id: remove-project-from-benchmark
version: 1
title: Removing Projects from a Benchmark Cluster
locale: en
visibility: authenticated
contexts:
  - benchmarks
intents:
  - remove project from benchmark
  - detach member from cluster
  - delete project from benchmark
  - unassign competitor
keywords:
  - remove project
  - detach member
  - membership deletion
  - data preservation
  - cluster settings
  - unassign
suggested_prompts:
  - "Does removing a project from a benchmark cluster delete the project?"
  - "How do I remove a member project from a cluster?"
actions:
  - open_benchmarks
related_articles:
  - add-project-to-benchmark
  - benchmark-settings
  - delete-benchmark-cluster
last_reviewed: 2026-09-05
---

## Short answer

Removing a project from a benchmark cluster detaches its membership from that comparison group. It strictly removes the association record; the underlying project, its crawl data, and all historical audit runs remain 100% intact.

## Steps

1. Open the benchmark cluster and navigate to Cluster Settings.
2. Scroll down to the Members list.
3. Find the project you wish to remove and click the Remove Member (trash or unlink) icon.
4. Confirm the detachment in the confirmation dialog.

## What happens next?

The project is unlinked from the cluster and no longer appears in this cluster's rankings or comparative charts. The project itself remains completely operational and accessible from the main Projects screen.

## Important notes

- Detaching a member project never deletes the project record, URLs, snapshots, or score history.
- If you remove the Primary institution, designate a new Primary member so gap analyses calculate correctly.
- You can re-add the removed project to the cluster at any time without data loss.
