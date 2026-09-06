---
id: discovery-stage
version: 1
title: "Stage 1: URL Discovery and Sitemap Parsing"
locale: en
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - what is discovery stage
  - how does sitemap parsing work
  - how urls are discovered
  - url crawl discovery
keywords:
  - discovery
  - sitemap
  - crawler
  - url discovery
  - xml sitemap
  - links
  - seed url
suggested_prompts:
  - "What happens during the Discovery stage?"
  - "How does GEOlyse discover pages on my website?"
actions:
  - open_history
  - open_project_overview
related_articles:
  - analysis-stages
  - content-extraction-stage
  - analysis-overview
last_reviewed: 2026-09-05
---

## Short answer

The Discovery stage is the first phase of the analysis pipeline, responsible for locating all relevant URLs across your website using XML sitemaps and internal hyperlink crawling.

## Steps

1. Open the Project Overview and verify that your configured seed URL and sitemap location are accurate.
2. Trigger an analysis run to launch Stage 1 (Discovery).
3. Switch to the Analysis History screen and select the active execution entry.
4. Locate the Discovery stage card to monitor the counter of discovered target URLs.
5. Review the discovered link inventory under the URL management tab once the stage concludes.

## What happens next?

The pipeline crawler first attempts to retrieve the project's configured XML sitemap or standard discovery endpoints like robots.txt and sitemap.xml. It parses all nested sitemap indexes and extracts qualifying page links that match your allowed domains and path prefixes. If sitemaps are unavailable or incomplete, the crawler inspects the homepage seed URL, extracting internal anchor tags up to your configured crawl depth. Each newly discovered URL is registered in the database, filtered against inclusion and exclusion rules, and queued for the subsequent extraction stage.

## Important notes

- URLs matching configured exclusion prefix rules are automatically discarded during discovery.
- Cross-domain links and external assets outside of configured allowed hosts are omitted from the crawl boundary.
- If your sitemap requires authentication or is blocked by access controls, discovery falls back to link crawling.
- The maximum URL count discovered is constrained by the project crawl limit parameter.
