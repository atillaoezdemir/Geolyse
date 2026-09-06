---
id: robots-txt-blocking
version: 1
title: Diagnosing Exclusions Caused by robots.txt
locale: en
visibility: authenticated
contexts:
  - project
  - urls
intents:
  - robots.txt exclusion
  - crawler respecting robots.txt
  - missing pages robots.txt
  - diagnose crawl exclusion
keywords:
  - robots.txt
  - disallow
  - exclusions
  - crawler rules
  - user-agent
  - discovery
suggested_prompts:
  - "Why are certain sections of my website not being crawled?"
  - "How does GEOlyse interpret robots.txt directives?"
actions:
  - open_site_fetch_admin
  - open_history
related_articles:
  - website-blocks-crawler
  - fetch-site
  - analysis-failed
last_reviewed: 2026-09-05
---

## Short answer
GEOlyse strictly adheres to the Robots Exclusion Protocol. If sections of a website are missing from discovered pages, the target site's robots.txt file likely contains Disallow rules blocking crawler access to those directories.

## Steps
1. In your browser, append /robots.txt to your target website domain (for example, https://example.edu/robots.txt).
2. Alternatively, test the domain's robots.txt using Site Fetch Admin.
3. Search the file for User-agent: * or dedicated bot entries that match your crawler profile.
4. Check whether key directories (such as /courses, /programs, or /pdf) are followed by a Disallow: directive.
5. If you own the website, update the robots.txt file on your web server to permit indexing of necessary educational paths.
6. Re-run project analysis once the updated robots.txt is accessible.

## What happens next?
During stage 1 (Discovery), the crawler fetches the updated robots.txt rules, clears previous path restrictions, and discovers all newly permitted URLs.

## Important notes
GEOlyse will never violate robots.txt Disallow directives, as ethical search engines and AI answer engines also respect these boundaries. If a path is disallowed, AI engines like Perplexity and ChatGPT will similarly fail to cite that content.
