---
id: data-and-analysis-lifecycle
version: 1
title: Der ganzheitliche Daten- und Analyse-Lebenszyklus
locale: de
visibility: authenticated
contexts:
  - global
intents:
  - wie laeuft die analyse pipeline ab
  - phasen eines audit laufs von crawl bis bericht
  - datenfluss und phasen der analyse
  - lebenszyklus der auditergebnisse
keywords:
  - lebenszyklus
  - pipeline phasen
  - crawling
  - extraktion
  - ocr
  - evaluierung
  - synthese
suggested_prompts:
  - "Welche Phasen durchlaeuft ein Projekt-Audit?"
  - "Wie werden gecrawlte Rohdaten in GEO-Scores umgewandelt?"
actions:
  - open_dashboard
  - open_projects
related_articles:
  - product-overview
  - privacy-and-data-retention
  - geo-and-generative-engine-optimization
last_reviewed: 2026-09-05
---

## Short answer

Jedes Projekt-Audit durchläuft eine automatisierte, fünfstufige Pipeline unter Prefect-Orchestrierung, die Rohdaten in aussagekräftige GEO-Scores und Aufgaben überführt.

## Steps

1. Phase 1 (Discovery): Der Crawler durchsucht die Zielwebsite innerhalb der konfigurierten Crawltiefe nach internen HTML-Links und PDF-Dateien.
2. Phase 2 (Inhaltsextraktion): Webseiten werden heruntergeladen, von Seitenelementen wie Navigation bereinigt und in standardisierten Text umgewandelt.
3. Phase 3 (PDF-Verarbeitung): Verlinkte PDFs werden geladen; eingescannte Dokumente durchlaufen eine optische Zeichenerkennung (OCR).
4. Phase 4 (KI-Evaluierung): Extrahierte Texte werden von KI-Modellen anhand der 6 kanonischen Kriterien bewertet und Zitate extrahiert.
5. Phase 5 (Synthese): Alle Einzelwertungen fließen in den Gesamt-GEO-Score, Kriterienradare, Themenlücken und priorisierte Handlungsempfehlungen ein.

## What happens next?

Nach Abschluss der Synthese wechselt der Status auf Abgeschlossen, die Projektansicht aktualisiert sich und formelle PDF-Prüfberichte können erzeugt werden.

## Important notes

- Pro Projekt kann immer nur ein einziger Analyselauf gleichzeitig aktiv sein, um Datenkonflikte auszuschließen.
- Pipeline-Läufe sind idempotent aufgebaut und können bei Fehlern sicher neu gestartet oder abgebrochen werden.
- Alle Zwischenergebnisse und Auswertungen bleiben unter der eindeutigen Run-ID dauerhaft archiviert und nachvollziehbar.
