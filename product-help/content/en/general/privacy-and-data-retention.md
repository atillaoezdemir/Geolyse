---
id: privacy-and-data-retention
version: 1
title: Privacy, Security, and Data Retention Policies
locale: en
visibility: authenticated
contexts:
  - global
  - account
intents:
  - how geolyse handles data retention and privacy
  - what data is stored during website audits
  - retention period for crawl and chat logs
  - gdpr and institutional data security compliance
keywords:
  - privacy
  - data retention
  - compliance
  - gdpr
  - cleanup
  - security
  - encryption
suggested_prompts:
  - "What website audit data does GEOlyse retain?"
  - "How long are Copilot conversations and raw crawl snapshots stored?"
actions:
  - open_account
related_articles:
  - account-security
  - data-and-analysis-lifecycle
  - admin-access
last_reviewed: 2026-09-05
---

## Short answer

GEOlyse adheres to strict European data privacy standards (GDPR) and secure retention practices, storing only publicly accessible website content and necessary audit metadata.

## Steps

1. Review data classification: GEOlyse solely collects publicly accessible website text, public PDF documents, and system performance metrics.
2. Understand conversation retention: Copilot chat sessions are stored securely in local database tables and can be cleared at any time.
3. Scheduled retention flows automatically prune obsolete raw crawl artifacts, OCR temporary files, and expired session tokens.
4. Audit logs maintain permanent records of analysis executions, score progression, and formal report deliverables.
5. In the event of project deletion, all associated pages, PDF records, scores, recommendations, and conversation threads are permanently cascaded.

## What happens next?

Automated maintenance flows ensure that temporary cache entries and staging buffers are systematically purged according to retention limits.

## Important notes

- GEOlyse does not ingest personal user credentials, private intranets, or paywalled sensitive data.
- All communication between client, backend API, and database services utilizes TLS encryption.
- The platform operates under a single-admin architectural boundary, eliminating cross-tenant data leakage risks.
