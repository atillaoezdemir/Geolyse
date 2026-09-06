---
id: url-validation
version: 1
title: Root URL Validation Rules
locale: en
visibility: authenticated
contexts:
  - projects
  - urls
intents:
  - url validation rules
  - why is my url invalid
  - root url format requirement
  - domain validation in geolyse
keywords:
  - url validation
  - canonical url
  - protocol scheme
  - hostname format
  - syntax check
  - http https
suggested_prompts:
  - "Why is my project root URL rejected as invalid?"
  - "What URL format does GEOlyse require for project setup?"
actions:
  - open_create_project
  - open_project_settings
related_articles:
  - project-required-details
  - unsupported-url
last_reviewed: 2026-09-05
---

## Short answer

GEOlyse validates root URLs to guarantee they use supported HTTP or HTTPS protocols, resolve to valid fully qualified domain names, and contain no malformed parameters.

## Steps

1. Check that your URL starts with a supported scheme: either `https://` or `http://`.
2. Ensure the domain portion consists of a valid hostname or fully qualified domain name with a standard top-level domain.
3. Remove any trailing file paths such as `/index.html`, query strings like `?ref=home`, or fragment hashes like `#top`.
4. Check that no non-standard characters or unencoded spaces exist within the address.
5. Paste the cleaned root URL into the input field and observe the validation feedback.

## What happens next?

When validation succeeds, the input border displays a green confirmation status and the submission button activates. The crawler uses this sanitized URL as the primary seed for sitemap discovery and internal link traversal.

## Important notes

- Protocols such as `ftp://`, `mailto:`, `tel:`, and `javascript:` are explicitly rejected by the validator.
- Localhost addresses (`http://localhost`) and private IP ranges cannot be crawled by public analysis workers.
- If your website enforces HTTPS redirection, enter the canonical `https://` address directly to avoid unnecessary redirect hops.
