---
id: site-fetch-overview
version: 1
title: Site Fetch Diagnostic Sandbox Overview
locale: en
visibility: authenticated
contexts:
  - global
  - admin
intents:
  - site fetch tool
  - test url extraction
  - diagnostic sandbox
  - debug website crawler
keywords:
  - site fetch
  - sandbox
  - crawler test
  - diagnostics
  - ad-hoc fetch
  - headers
suggested_prompts:
  - "What is the Site Fetch diagnostic sandbox?"
  - "How do I test URL scraping without creating a project?"
actions:
  - open_site_fetch_admin
  - open_dashboard
related_articles:
  - fetch-site
  - manual-page-evaluation
  - website-blocks-crawler
last_reviewed: 2026-09-05
---

## Short answer
The Site Fetch diagnostic sandbox is an administrative utility for performing isolated, on-demand crawls of arbitrary web pages without creating a project or initiating a full audit pipeline.

## Steps
1. Select Site Fetch Admin from the left navigation sidebar.
2. Review the sandbox interface containing the single-URL fetch bar and diagnostics panel.
3. Enter any target URL to verify HTTP reachability, SSL handshake validity, and crawler access.
4. Inspect the resulting HTTP status codes, server headers, and extracted markdown text.
5. Use the preview pane to confirm whether main article content was successfully isolated from navigation boilerplate.

## What happens next?
The sandbox executes an isolated HTTP request using the standard GEOlyse crawler engine. It parses the document and displays raw diagnostic data directly in your browser session without altering database records.

## Important notes
Data generated in the Site Fetch sandbox is purely ephemeral. Results are not written to project history tables, recommendations dashboards, or benchmark scorecards. Use this tool to diagnose crawler blocking or verify content extraction before defining production crawl scopes.
