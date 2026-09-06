---
id: fetch-site
version: 1
title: Fetching Ad-Hoc URLs with Site Fetch
locale: en
visibility: authenticated
contexts:
  - global
  - admin
intents:
  - fetch url diagnostics
  - test crawl single page
  - inspect raw html extraction
  - debug page response
keywords:
  - fetch site
  - diagnostics
  - status code
  - response headers
  - extracted markdown
suggested_prompts:
  - "How do I fetch and inspect a single web page?"
  - "Where can I see extracted markdown for a specific URL?"
actions:
  - open_site_fetch_admin
related_articles:
  - site-fetch-overview
  - website-blocks-crawler
  - robots-txt
last_reviewed: 2026-09-05
---

## Short answer
Fetching an ad-hoc URL with Site Fetch tests whether a target domain accepts the GEOlyse crawler user-agent, validates HTTP response codes, and lets you inspect extracted markdown and document headers.

## Steps
1. Go to Site Fetch Admin.
2. Paste the target URL (including https://) into the URL test field.
3. Choose whether to simulate standard browser headers or the official GEOlyse crawler bot agent.
4. Click Fetch URL to initiate the test connection.
5. Toggle between the Extracted Markdown, Raw HTML, Response Headers, and Metadata tabs to inspect the returned content.

## What happens next?
The diagnostic service sends the HTTP request, follows redirects up to the maximum redirect limit, strips HTML tags using the standard platform extractor, and renders the extracted text.

## Important notes
If the request returns HTTP 403 Forbidden or 429 Too Many Requests, the remote server has an active web application firewall (WAF) or rate limiter. Use the diagnostic response headers to verify whether Cloudflare or AWS WAF is challenging the connection.
