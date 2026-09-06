---
id: invalid-ssl
version: 1
title: Resolving TLS and SSL Certificate Validation Errors
locale: en
visibility: authenticated
contexts:
  - project
  - admin
intents:
  - ssl certificate error
  - tls handshake failure
  - invalid certificate
  - https connection failed
keywords:
  - ssl
  - tls
  - certificate
  - handshake
  - https
  - security
suggested_prompts:
  - "Why is my analysis failing with an SSL certificate error?"
  - "How do I fix TLS handshake issues during crawl discovery?"
actions:
  - open_site_fetch_admin
  - contact_support
related_articles:
  - website-blocks-crawler
  - fetch-site
  - contact-support
last_reviewed: 2026-09-05
---

## Short answer
Analysis runs fail during discovery if the target website possesses an expired, self-signed, or improperly configured TLS/SSL certificate. GEOlyse requires valid HTTPS certificates to protect data transport integrity.

## Steps
1. Open the project root URL in a modern web browser and inspect the security padlock in the address bar.
2. Note any browser warnings regarding expired validity dates, domain mismatches, or missing intermediate certificates.
3. Open Site Fetch Admin and attempt to fetch the root URL to inspect raw SSL handshake error traces.
4. Verify that the project domain matches the Common Name (CN) or Subject Alternative Names (SAN) on the certificate.
5. Have your server administrator renew or reconfigure the certificate chain using a recognized Certificate Authority (CA).
6. Re-launch the analysis run once the certificate is valid.

## What happens next?
Once the web server presents a trusted certificate chain, the crawler establishes secure TLS connections without negotiation errors and completes content extraction.

## Important notes
Bypassing SSL verification is disabled by default to prevent man-in-the-middle attacks and ensure accurate evaluation of web security signals. Modern search and AI engines penalize websites with invalid or untrusted SSL configurations.
