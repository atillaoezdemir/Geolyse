---
id: analysis-overview
version: 1
title: Übersicht über GEOlyse-Analysepipelines
locale: de
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - Analysepipeline verstehen
  - Funktionsweise der Analyse
  - Überblick über Website-Audit
  - Workflow der Analyse
keywords:
  - Pipeline
  - Orchestrierung
  - Prefect
  - Audit
  - Workflow
  - Phasen
  - Architektur
suggested_prompts:
  - "Wie funktioniert die GEOlyse-Analysepipeline?"
  - "Was sind die Hauptkomponenten eines Analyselaufs?"
actions:
  - open_history
  - start_analysis
  - open_project_overview
related_articles:
  - analysis-stages
  - start-analysis
  - pipeline-status
last_reviewed: 2026-09-05
---

## Short answer

Die GEOlyse-Analysepipeline ist ein automatisiertes, durch Prefect orchestriertes Auditsystem, das Ihre Website-Inhalte systematisch erfasst, bereinigt, analysiert und anhand von Kriterien der Generative Engine Optimization bewertet.

## Steps

1. Wählen Sie das gewünschte Zielprojekt aus der Projektliste in der Hauptnavigation aus.
2. Überprüfen Sie die hinterlegten Crawl-Grenzen, Sitemap-URLs und Host-Vorgaben in der Projektübersicht.
3. Klicken Sie auf die Schaltfläche Analyse starten, um einen neuen Audit-Zyklus zu initialisieren.
4. Wechseln Sie in die Analysehistorie, um den Fortschritt der fünf sequentiellen Pipelinestufen in Echtzeit zu verfolgen.
5. Begutachten Sie nach Abschluss die aktualisierten GEO-Scores, Vergleichswerte und priorisierten Handlungsempfehlungen.

## What happens next?

GEOlyse registriert einen persistenten Lauf-Datensatz mit einer eindeutigen UUID und übergibt die Aufgabe an die Prefect-Workflow-Engine. Die Pipeline durchläuft fünf aufeinanderfolgende Phasen: URL-Discovery, HTML-Inhaltsextraktion, PDF-Verarbeitung mit optischer Zeichenerkennung (OCR), multikriterielle LLM-Bewertung sowie abschließende Score- und Empfehlungssynthese. Sämtliche Text-Snapshots, PDF-Dokumente und Einzelbewertungen werden transaktionssicher in der Datenbank abgelegt. Sobald die Synthese abgeschlossen ist, aktualisieren sich die Gesamtmetriken und Dashboard-Karten des Projekts automatisch.

## Important notes

- Nur authentifizierte Administratoren besitzen die Berechtigung, Analysepipelines zu starten oder abzubrechen.
- Pro Projekt ist stets nur ein aktiver Lauf zulässig; parallele Ausführungen werden durch einen Nebenläufigkeitsschutz blockiert.
- Die Ausführungsdauer richtet sich nach Seitenumfang, Dokumentenzahl und Verfügbarkeit der LLM-Ressourcen.
- Abgeschlossene Läufe verbleiben unveränderlich in der Analysehistorie und ermöglichen langfristige Trendvergleiche.
