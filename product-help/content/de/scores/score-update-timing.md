---
id: score-update-timing
version: 1
title: Zeitpunkt und Ablauf der Score-Aktualisierung
locale: de
visibility: authenticated
contexts:
  - scores
  - projects
intents:
  - wann aktualisiert sich der score
  - warum ändert sich punktzahl nicht sofort
  - zeitpunkt der score berechnung
  - pipeline abschluss und punktestand
keywords:
  - aktualisierungszeitpunkt
  - synthesestufe
  - pipeline abschluss
  - neuberechnung
  - re-analyse
  - metriken
suggested_prompts:
  - "Warum aktualisiert sich mein Score nach Webseiten-Änderungen nicht sofort?"
  - "In welcher Phase der Pipeline werden die Scores errechnet?"
  - "Wie lange dauert es, bis ein neuer GEO-Score sichtbar ist?"
actions:
  - open_history
  - start_analysis
related_articles:
  - score-change
  - score-history
  - reanalyze-after-fix
last_reviewed: 2026-09-05
---

## Short answer

GEO-Scores aktualisieren sich nicht in Echtzeit bei Bearbeitung Ihrer Webseiten im CMS; die Neuberechnung erfolgt ausschließlich nach vollständigem Durchlauf von Stufe 5 (Synthesestufe) einer GEOlyse-Analysepipeline.

## Steps

1. Nehmen Sie die gewünschten Text-, Struktur- oder Metadaten-Anpassungen in Ihrem externen CMS vor und veröffentlichen Sie diese.
2. Wechseln Sie in Ihr GEOlyse-Projekt und stellen Sie sicher, dass keine andere Analyse aktiv ist.
3. Starten Sie eine Analyse über die Schaltfläche **Analyse starten** in der Projektkopfzeile oder wählen Sie eine gezielte Seitenanalyse im Aufgabenbereich.
4. Verfolgen Sie den Pipeline-Fortschritt über die fünf Phasen: Discovery, Extraktion, PDF-Verarbeitung, LLM-Evaluation und Synthese.
5. Aktualisieren Sie nach Abschluss des Laufs die Ansicht im Reiter **GEO-Score**.

## What happens next?

In Stufe 5 fasst der Synthese-Worker die Einzelbewertungen aller Seiten zusammen, berechnet die Kriterienmittelwerte neu und speichert die finalen Metriken in der Datenbank.

## Important notes

- Änderungen im externen CMS haben keinerlei Auswirkungen auf das GEOlyse-Dashboard, bis der Crawler die Seiten erneut erfasst und bewertet.
- Schlägt eine Pipeline fehl oder wird abgebrochen, bleibt der vorherige Punktestand unverändert gültig.
- Vollständige Projektdurchläufe dauern je nach URL-Limit, PDF-Anzahl und OCR-Umfang typischerweise zwischen 5 und 25 Minuten.
