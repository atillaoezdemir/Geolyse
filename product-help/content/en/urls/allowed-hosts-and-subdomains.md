---
id: allowed-hosts-and-subdomains
version: 1
title: Allowed Hosts and Subdomains
locale: en
visibility: authenticated
contexts:
  - urls
  - projects
intents:
  - configure allowed hosts
  - crawl subdomains in project
  - multi-domain crawl scope
  - allow external hostnames
keywords:
  - allowed hosts
  - subdomains
  - hostname whitelist
  - cross-domain crawl
  - domain scope
  - crawl boundary
suggested_prompts:
  - "Can GEOlyse crawl subdomains like research.example.com?"
  - "How do I add additional allowed hostnames to my project?"
actions:
  - open_project_settings
related_articles:
  - url-scope-overview
  - crawl-limits
last_reviewed: 2026-09-05
---

## Short answer

By default, GEOlyse restricts crawls to the exact root domain hostname. You can configure Allowed Hosts to permit crawling across specific subdomains and related organizational hosts.

## Steps

1. Open Project Settings and scroll to the **Crawl Scope** section.
2. Locate the **Allowed Hosts and Subdomains** setting panel.
3. Review the primary root host automatically added during project creation.
4. Add secondary hostnames or subdomains (e.g., `research.example.edu` or `library.example.edu`) to the list.
5. Click **Save Changes** to update the host whitelist.

## What happens next?

During link discovery, hyperlinks targeting listed subdomains are treated as internal project pages rather than external links, allowing the crawler to follow and evaluate them.

## Important notes

- External links to domains not present in the Allowed Hosts list are ignored.
- If a subdomain represents a distinct institutional property with separate branding, consider creating a standalone project for it.
- Updating allowed hosts does not delete previously audited content or existing project records.
