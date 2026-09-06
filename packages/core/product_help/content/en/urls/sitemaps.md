---
id: sitemaps
version: 1
title: XML Sitemap Processing
locale: en
visibility: authenticated
contexts:
  - urls
  - projects
intents:
  - xml sitemap discovery
  - how sitemaps are used
  - configure sitemap url
  - sitemap index parsing
keywords:
  - sitemap
  - xml sitemap
  - sitemap index
  - canonical urls
  - discovery seed
  - crawl scope
suggested_prompts:
  - "How does GEOlyse use XML sitemaps to discover pages?"
  - "Can I configure a custom sitemap URL in project settings?"
actions:
  - open_project_settings
related_articles:
  - robots-txt
  - url-discovery
last_reviewed: 2026-09-05
---

## Short answer

GEOlyse automatically detects and parses XML sitemaps referenced in robots.txt or standard root locations, rapidly seeding the discovery queue with canonical website URLs.

## Steps

1. Open Project Settings and navigate to the **Crawl Scope** or **Sitemaps** section.
2. By default, GEOlyse checks standard paths such as `/sitemap.xml` and references declared in `robots.txt`.
3. If your sitemap resides at a custom endpoint, enter the full sitemap address in the **Custom Sitemap URL** field.
4. Click **Save Changes** to update your sitemap configuration.
5. Trigger an analysis run to initiate automated sitemap parsing.

## What happens next?

The discovery worker downloads the sitemap or sitemap index, validates all listed URL entries against allowed hostnames, and populates the candidate extraction queue.

## Important notes

- Sitemaps containing thousands of URLs remain strictly bounded by your project's Maximum URLs limit.
- Entries in sitemaps are still filtered by your configured path inclusion and exclusion prefix rules.
- Sitemap discovery ensures that deep pages lacking prominent header links are identified and audited.
