---
id: copilot-language-support
version: 1
title: Bilingual Language Support in GEOlyse Copilot
locale: en
visibility: authenticated
contexts:
  - global
  - copilot
intents:
  - copilot language support
  - use copilot in german
  - switch copilot language
  - bilingual ai assistant
keywords:
  - language
  - german
  - english
  - bilingual
  - localization
  - translations
suggested_prompts:
  - "Can I use Copilot in both German and English?"
  - "How does Copilot decide which language to respond in?"
actions:
  - open_dashboard
related_articles:
  - copilot-overview
  - ask-a-question
  - sources-and-citations
last_reviewed: 2026-09-05
---

## Short answer
GEOlyse Copilot provides full native support for English and German. It automatically delivers responses, citations, suggested prompt chips, and action labels in the language matching your active user interface preference.

## Steps
1. Click the language switcher icon in the main platform header to toggle between English and German.
2. Open the Copilot drawer by clicking the chat toggle button.
3. Notice that suggested prompt chips, header titles, and empty state cards immediately display in your chosen language.
4. Ask a question in your preferred language regarding platform features or audit results.
5. Review the localized response, which references canonical documentation articles authored specifically in that language.

## What happens next?
The retrieval pipeline scopes documentation searches to the matching locale directory, ensuring cited help articles and terminology align perfectly with the on-screen user interface.

## Important notes
If you submit a German prompt while the UI is set to English, Copilot intelligently answers in German while referencing relevant documentation. For full consistency with button labels and menu names, keep your prompt language aligned with your interface language.
