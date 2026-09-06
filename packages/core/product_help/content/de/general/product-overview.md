---
id: product-overview
version: 1
title: Plattformarchitektur und Produktübersicht
locale: de
visibility: authenticated
contexts:
  - global
intents:
  - geolyse plattformarchitektur verstehen
  - wie geolyse websites bewertet
  - produktuebersicht und workflow
  - funktionen von geolyse im ueberblick
keywords:
  - architektur
  - produktuebersicht
  - funktionen
  - workflow
  - evaluierungspipeline
  - bewertung
suggested_prompts:
  - "Welche Kernfunktionen bietet GEOlyse?"
  - "Wie bewertet GEOlyse Websites fuer KI-Suchmaschinen?"
actions:
  - open_dashboard
  - open_projects
related_articles:
  - welcome
  - geo-and-generative-engine-optimization
  - data-and-analysis-lifecycle
last_reviewed: 2026-09-05
---

## Short answer

GEOlyse ist eine Auditplattform, die die Sichtbarkeit von Webinhalten in generativen KI-Antwortmaschinen wie ChatGPT, Perplexity und Gemini misst und optimiert.

## Steps

1. Datenerfassung: Die Plattform crawlt Webseiten und lädt verknüpfte PDF-Dokumente gemäß definierter Host- und Pfadregeln herunter.
2. Extraktion und OCR: HTML-Quelltexte werden bereinigt und strukturiert, während PDF-Dateien durch Textextraktion und OCR erschlossen werden.
3. KI-Kriterienbewertung: Jeder Inhalt wird anhand der 6 kanonischen Kriterien (Coverage, Evidence, Coherence, Clarity, Authority, Citation) analysiert.
4. Synthese und Score: Einzelergebnisse aggregieren sich zu einem ganzheitlichen GEO-Score mit detaillierten Signalanalysen.
5. Optimierung und Berichte: Priorisierte Aufgaben und exportierbare PDF-Prüfberichte leiten redaktionelle Verbesserungen gezielt an.

## What happens next?

Die Auditergebnisse werden in den Projektbereichen visualisiert, inklusive Kriterienradaren, Zitationsanalysen und dem globalen Aufgaben-Dashboard für kontinuierliche Qualitätssicherung.

## Important notes

- Sämtliche Bewertungen basieren auf standardisierten Kriterien, die das Zitationsverhalten moderner Sprachmodelle widerspiegeln.
- Benchmark-Cluster ermöglichen vergleichende Analysen über mehrere Domains hinweg, ohne deren Projektdaten zu verändern.
- Copilot unterliegt strengen Sicherheitsgrenzen und kann weder Zugangsdaten ändern noch Projekte löschen.
