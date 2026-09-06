---
id: navigation-actions
version: 1
title: Interactive Navigation Actions in Copilot
locale: en
visibility: authenticated
contexts:
  - global
  - copilot
intents:
  - navigation actions
  - quick jump buttons
  - open screen from copilot
  - copilot action buttons
keywords:
  - navigation
  - actions
  - buttons
  - deep link
  - routing
  - registry
suggested_prompts:
  - "How do navigation action buttons work in Copilot?"
  - "Can Copilot take me directly to the settings page?"
actions:
  - open_dashboard
  - open_projects
related_articles:
  - pending-actions
  - confirm-or-cancel-action
  - suggested-prompts
last_reviewed: 2026-09-05
---

## Short answer
Copilot embeds interactive navigation action buttons directly inside chat messages. These buttons allow you to jump instantly to relevant platform screens—such as Analysis History, Project Settings, or Benchmarks—without searching through navigation menus.

## Steps
1. Ask Copilot where to locate a specific configuration setting, report view, or score dashboard.
2. Examine the response for branded action buttons displayed immediately beneath the message text (for example, Open project settings or Open analysis history).
3. Click the navigation action button that corresponds to your intended task.
4. The main workspace view transitions immediately to the target platform screen.
5. Your open Copilot session remains active in the side drawer, allowing you to continue asking follow-up questions seamlessly.

## What happens next?
The client-side router navigates to the resolved screen path, pre-selecting relevant tabs and automatically applying active project filters where appropriate.

## Important notes
All navigation action buttons conform strictly to the platform Action Registry, ensuring they always point to valid, authorized application routes. In Project Mode, links automatically embed the current project identifier, preventing routing errors or missing context.
