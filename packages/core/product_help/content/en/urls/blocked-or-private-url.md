---
id: blocked-or-private-url
version: 1
title: Blocked or Private URLs
locale: en
visibility: authenticated
contexts:
  - urls
  - troubleshooting
intents:
  - blocked url troubleshooting
  - private intranet urls
  - firewall blocked pages
  - http 403 401 error crawl
keywords:
  - blocked url
  - private url
  - intranet
  - firewall
  - http 403
  - http 401
suggested_prompts:
  - "Why cannot GEOlyse crawl my intranet or staging site?"
  - "How does the crawler handle password-protected pages?"
actions:
  - open_project_settings
related_articles:
  - robots-txt
  - unsupported-url
last_reviewed: 2026-09-05
---

## Short answer

GEOlyse audits publicly accessible web content; pages protected by login forms, HTTP authentication, CAPTCHAs, or internal intranet firewalls cannot be fetched by the crawler.

## Steps

1. Inspect the analysis logs under **Run Detail** for HTTP 401 (Unauthorized) or 403 (Forbidden) error status codes.
2. Verify whether the target URL requires an active user session, VPN connection, or SSO authentication.
3. If auditing staging environments, ensure the staging server allows public inbound requests or whitelists crawler IP addresses.
4. Remove restricted URLs from your project scope or configure path exclusions for `/admin` or `/intranet` areas.
5. Save settings and launch a new analysis run on publicly available content.

## What happens next?

URLs that cannot be retrieved due to access barriers are recorded with error statuses in the run logs without terminating the rest of the crawl pipeline.

## Important notes

- GEOlyse does not store user login credentials or bypass security paywalls.
- Content must be publicly crawlable by generative AI search engines to generate meaningful GEO scores.
- Blocked URLs never delete project records or alter previously established audit findings.
