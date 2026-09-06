---
id: admin-access
version: 1
title: Single-Admin Architecture and Protected Areas
locale: en
visibility: authenticated
contexts:
  - global
  - account
  - admin
intents:
  - understanding the single admin access model
  - protected administrative areas in geolyse
  - why multi-user roles are not used
  - accessing administrative system controls
keywords:
  - admin access
  - single-admin
  - roles
  - permissions
  - protected routes
  - system admin
suggested_prompts:
  - "How does the single-admin model work in GEOlyse?"
  - "What protected administrative areas exist in the platform?"
actions:
  - open_account
  - open_ai_pipeline_admin
related_articles:
  - account-profile
  - account-security
  - platform-navigation
last_reviewed: 2026-09-05
---

## Short answer

GEOlyse operates on a streamlined single-admin architectural foundation, providing one designated administrator with full operational, audit, and diagnostic authority without multi-tenant role complexity.

## Steps

1. Sign in with the primary administrator credentials to unlock all operational modules and system configuration panels.
2. Manage project lifecycles: create projects, customize crawl boundaries, trigger multi-criteria pipeline audits, and generate publication-ready formal reports.
3. Access the AI Pipeline Admin screen to examine underlying LLM evaluation prompt templates, stage activation toggles, and criteria weightings.
4. Open the Site Fetch Admin sandbox to diagnose ad-hoc URL extraction and perform manual test evaluations on isolated web pages.
5. Oversee institutional data retention rules, benchmark cluster comparisons, and system maintenance tasks.

## What happens next?

All platform modifications, audit triggers, and report generations execute under the authoritative context of the single authenticated administrator.

## Important notes

- GEOlyse intentionally avoids complex multi-tenant workspaces, user invitations, and hierarchical role-based access control (RBAC) tiers.
- The single-admin design provides maximum operational clarity and prevents inadvertent data cross-contamination between competing departments.
- Infrastructure variables, AI provider API secrets, and database credentials remain secured at the host environment layer outside the web UI.
