---
id: global-and-project-copilot
version: 1
title: Global Versus Project-Scoped Copilot Modes
locale: en
visibility: authenticated
contexts:
  - global
  - copilot
intents:
  - global vs project copilot
  - copilot context mode
  - switch copilot scope
  - project specific assistant
keywords:
  - global copilot
  - project copilot
  - scope
  - context
  - mode
  - isolation
suggested_prompts:
  - "What is the difference between Global and Project Copilot?"
  - "How does Copilot know which project I am viewing?"
actions:
  - open_dashboard
  - open_projects
related_articles:
  - copilot-overview
  - copilot-conversation-history
  - pending-actions
last_reviewed: 2026-09-05
---

## Short answer
Copilot operates in two distinct modes: Global Mode for cross-project guidance, general platform help, and benchmark insights; and Project-Scoped Mode for in-depth analysis of a specific website audit and its pages.

## Steps
1. Observe the badge displayed at the top of the Copilot drawer.
2. When navigating the Global Dashboard, Benchmarks, or Tasks, Copilot activates Global Mode.
3. Click into any specific project from the Projects catalog.
4. The badge automatically changes to Project Mode, showing the active project name.
5. Ask questions relevant to that website's crawl data, criteria scores, or linked PDF findings.
6. Return to the global dashboard to resume general platform inquiries.

## What happens next?
In Project Mode, queries query database models belonging exclusively to that project ID. In Global Mode, responses focus on platform-wide concepts and comparative cluster benchmarks.

## Important notes
Project-specific mutation actions (such as triggering an audit or marking recommendations completed) are only available in Project-Scoped Mode. Conversation histories remain isolated between different project scopes.
