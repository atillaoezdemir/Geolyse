---
id: formal-report-language
version: 1
title: Formal Report Language Selection
locale: en
visibility: authenticated
contexts:
  - projects
  - reports
intents:
  - change report language
  - generate report in German
  - formal report language options
  - English audit report
keywords:
  - report language
  - german
  - english
  - bilingual narrative
  - executive summary
  - translation
suggested_prompts:
  - "Can I generate a formal report in German?"
  - "Does the report language depend on the website language?"
actions:
  - open_reports
related_articles:
  - generate-formal-report
  - download-formal-report
  - formal-report-preview
last_reviewed: 2026-09-05
---

## Short answer

GEOlyse supports generating formal reports in both English and German. The selected report language determines the entire executive narrative, criteria descriptions, section headings, and recommendations, regardless of the original language of your audited website.

## Steps

1. Open the Reports section and initiate report generation.
2. In the language dropdown, select either English (en) or German (de).
3. Verify your selection before clicking generate, as the generated document language is immutable once compiled.
4. If you require both languages for the same audit, generate a second report targeting the alternate language.

## What happens next?

The narrative synthesis engine uses prompt templates localized specifically for German academic administration or international English executive presentation. All metric labels and recommendation steps align with the chosen locale.

## Important notes

- Audited website pages in German can be compiled into an English formal report and vice versa.
- Quoted page excerpts retain their original source language inside evidence citation blocks for authenticity.
- Document numbers and verification hashes are uniquely assigned to each language version independently.
