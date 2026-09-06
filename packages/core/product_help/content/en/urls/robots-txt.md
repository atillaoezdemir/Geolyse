---
id: robots-txt
version: 1
title: Respecting robots.txt Rules
locale: en
visibility: authenticated
contexts:
  - urls
  - projects
intents:
  - robots txt handling
  - how crawler obeys robots txt
  - blocked by robots txt
  - crawler user agent policy
keywords:
  - robots.txt
  - disallow directives
  - user-agent
  - crawler etiquette
  - blocked paths
  - web compliance
suggested_prompts:
  - "Does the GEOlyse crawler respect robots.txt rules?"
  - "Why are certain pages marked as blocked by robots.txt?"
actions:
  - open_project_settings
related_articles:
  - sitemaps
  - blocked-or-private-url
last_reviewed: 2026-09-05
---

## Short answer

GEOlyse strictly adheres to robots.txt standards, honoring Disallow directives and crawl-delay instructions to respect web server policies and maintain ethical crawling practices.

## Steps

1. At the beginning of an audit run, the discovery worker requests `https://example.com/robots.txt`.
2. The crawler evaluates rules specified for the GEOlyse user-agent or the generic wildcard (`*`) user-agent.
3. Any URL path matching an active `Disallow:` directive is tagged as blocked and excluded from the extraction queue.
4. Review blocked URLs in the discovery logs under **Run Detail** or within Project Settings.
5. To allow GEOlyse to audit a blocked section, update your web server's robots.txt file to permit the crawler.

## What happens next?

Blocked pages are flagged with a blocked status in the run records and skipped during content downloading, OCR, and AI scoring, preventing compliance violations.

## Important notes

- Administrators cannot bypass valid robots.txt disallow directives within GEOlyse settings.
- Adhering to robots.txt protects target institutional servers from overload and policy breaches.
- Modifying robots.txt compliance rules on your external server will take effect on the next pipeline run.
