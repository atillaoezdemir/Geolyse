---
id: download-formal-report
version: 1
title: Downloading Formal Reports as PDF
locale: en
visibility: authenticated
contexts:
  - projects
  - reports
intents:
  - download formal report pdf
  - save audit report pdf
  - export formal report
  - download audit document
keywords:
  - download pdf
  - formal report
  - sha256 hash
  - executive deliverable
  - publication ready
  - document export
suggested_prompts:
  - "How do I download the formal audit report as a PDF?"
  - "Is the generated PDF cryptographically verifiable?"
actions:
  - open_reports
related_articles:
  - formal-report-preview
  - formal-report-history
  - export-report-data
last_reviewed: 2026-09-05
---

## Short answer

You can download any completed formal report as a publication-grade PDF directly from the Reports screen or preview. The PDF includes institutional headers, criteria charts, evidence citations, and a tamper-evident SHA-256 integrity hash.

## Steps

1. Go to the Reports section of your project.
2. Locate the desired report in the archive list or open its in-browser preview.
3. Click the Download PDF button.
4. The browser downloads the PDF file, named with the project slug, document number, and generation date.

## What happens next?

You receive a self-contained PDF document formatted for formal committee distribution. The document includes the official GEOlyse score seal, criteria radar, page-level evidence, and prioritized task recommendations.

## Important notes

- Each generated PDF is stamped with a unique SHA-256 hash printed in the footer for verification.
- The PDF binary is permanently stored in the GEOlyse database and will be identical on every download.
- No external internet connection is required by stakeholders to open or view the exported PDF.
