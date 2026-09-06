---
id: website-blocks-crawler
version: 1
title: Overcoming Crawler Blocking and Firewall Restrictions
locale: en
visibility: authenticated
contexts:
  - project
  - admin
intents:
  - website blocks crawler
  - http 403 forbidden
  - cloudflare blocking
  - waf blocking crawl
keywords:
  - crawler blocked
  - http 403
  - cloudflare
  - waf
  - rate limit
  - firewall
suggested_prompts:
  - "Why is my target website returning HTTP 403 to the crawler?"
  - "How do I resolve Cloudflare or firewall crawler blocks?"
actions:
  - open_site_fetch_admin
  - open_ai_pipeline_admin
related_articles:
  - robots-txt
  - fetch-site
  - invalid-ssl
last_reviewed: 2026-09-05
---

## Short answer
If a crawl terminates prematurely or logs HTTP 403 Forbidden or 429 Too Many Requests errors, the target web server has blocked the GEOlyse crawler via a Web Application Firewall (WAF) or bot protection service.

## Steps
1. Open Site Fetch Admin to perform a single isolated fetch on the failing URL.
2. Examine the response status code and server headers (such as cf-ray, server: cloudflare, or akamai).
3. Check whether the page responds with an interactive JavaScript captcha challenge rather than HTML content.
4. Navigate to AI Pipeline Admin > Limits and increase the Domain Rate Limit delay to 1000ms or higher.
5. If you manage the target website, add the GEOlyse crawler user-agent and host IP address to your WAF allowlist.
6. Re-test the URL in Site Fetch Admin to ensure HTTP 200 OK before launching a full project analysis.

## What happens next?
Once firewall rules or crawler delays are calibrated, the crawler traverses web pages cleanly without triggering automatic bot mitigation filters.

## Important notes
GEOlyse crawls strictly in accordance with polite web standards. Never attempt to overwhelm remote servers by setting zero-delay concurrency. Always coordinate with institution webmasters when auditing sensitive production networks.
