---
id: discovery-stage
version: 1
title: "Stufe 1: URL-Discovery und Sitemap-Parsing"
locale: de
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - Was ist die Discovery-Stufe
  - Wie funktioniert Sitemap-Parsing
  - Wie werden URLs entdeckt
  - URL-Crawl-Discovery
keywords:
  - Discovery
  - Sitemap
  - Crawler
  - URL-Erkennung
  - XML-Sitemap
  - Links
  - Start-URL
suggested_prompts:
  - "Was geschieht in der Discovery-Phase?"
  - "Wie erkennt GEOlyse Seiten auf meiner Website?"
actions:
  - open_history
  - open_project_overview
related_articles:
  - analysis-stages
  - content-extraction-stage
  - analysis-overview
last_reviewed: 2026-09-05
---

## Short answer

Die Discovery-Stufe ist die erste Phase der Analysepipeline; sie identifiziert alle relevanten Ziel-URLs Ihrer Website anhand von XML-Sitemaps und internen Hyperlinks.

## Steps

1. Öffnen Sie die Projektübersicht und prüfen Sie die hinterlegte Start-URL sowie den Sitemap-Pfad.
2. Starten Sie einen Analyselauf, um Stufe 1 (Discovery) zu initiieren.
3. Wechseln Sie in die Analysehistorie und öffnen Sie den aktiven Ausführungseintrag.
4. Beobachten Sie auf der Stufenkarte Discovery den Zähler der erfassten URLs.
5. Prüfen Sie nach Abschluss der Stufe das Verzeichnis der erfassten Seiten im URL-Bereich.

## What happens next?

Der Crawler ruft zunächst die hinterlegte XML-Sitemap oder Standardpfade wie robots.txt und sitemap.xml ab. Er verarbeitet verschachtelte Sitemap-Indizes und filtert gefundene URLs anhand Ihrer Host- und Pfadvorgaben. Falls keine Sitemap vorliegt, navigiert der Crawler ausgehend von der Start-URL über interne Links bis zur definierten maximalen Crawl-Tiefe. Jede gültige URL wird in der Projektdatenbank erfasst, gegen Ausschlussregeln abgeglichen und für die nachfolgende Extraktionsstufe bereitgestellt.

## Important notes

- URLs, die mit definierten Ausschlusspräfixen übereinstimmen, werden während der Discovery automatisch verworfen.
- Externe Verlinkungen außerhalb der freigegebenen Host-Domains werden nicht in den Audit-Umfang aufgenommen.
- Bei geschützten oder blockierten Sitemaps greift der Crawler auf das rekursive Seiten-Crawling zurück.
- Die maximale Anzahl erfasster URLs wird durch das in den Projekteinstellungen definierte Limit begrenzt.
