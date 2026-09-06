---
id: add-url-to-project-scope
version: 1
title: Adding URLs to Project Scope
locale: en
visibility: authenticated
contexts:
  - urls
  - projects
intents:
  - add url to scope
  - manual url inclusion
  - crawl specific page
  - include new url for audit
keywords:
  - add url
  - manual inclusion
  - crawl scope
  - target page
  - priority url
  - scope configuration
suggested_prompts:
  - "How do I manually add a specific URL to my project audit?"
  - "Can I audit pages that are not listed in my website sitemap?"
actions:
  - open_project_settings
related_articles:
  - url-scope-overview
  - remove-url-from-project-scope
last_reviewed: 2026-09-05
---

## Short answer

You can manually add specific web page or PDF URLs in Project Settings, ensuring high-priority landing pages or unlinked orphan documents are evaluated during audits.

## Steps

1. Open the target project and navigate to the **Settings** tab.
2. Select the **Crawl Scope** configuration section.
3. Locate the **Manual URLs** or **Included URLs** management table.
4. Click the **Add URL** button.
5. Enter the fully qualified URL (beginning with http:// or https://) matching the project's allowed hosts.
6. Click **Save** to confirm the addition.

## What happens next?

The added URL is marked as an explicit candidate for analysis. In the next pipeline run, the crawler prioritizes this address alongside sitemap entries, ensuring it is extracted and scored.

## Important notes

- Manually added URLs must belong to the domain or subdomains defined in Allowed Hosts.
- Adding a URL to the scope does not overwrite or delete existing project data.
- If the added URL is blocked by robots.txt, the crawler will not be able to fetch its HTML content.
