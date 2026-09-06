---
id: content-extraction-stage
version: 1
title: "Stufe 2: HTML-Inhaltsextraktion und Bereinigung"
locale: de
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - Wie HTML extrahiert wird
  - Inhaltsextraktions-Stufe
  - HTML-Bereinigung
  - Textextraktionsprozess
keywords:
  - Extraktion
  - HTML
  - DOM-Bereinigung
  - Worker Flow
  - Sanitizing
  - Textextraktion
  - Snapshots
suggested_prompts:
  - "Wie verarbeitet die Extraktionsstufe das HTML?"
  - "Welche Daten werden bei der Seitenextraktion erfasst?"
actions:
  - open_history
  - open_project_overview
related_articles:
  - discovery-stage
  - pdf-processing-stage
  - llm-evaluation-stage
last_reviewed: 2026-09-05
---

## Short answer

Stufe 2 (Inhaltsextraktion) lädt die HTML-Seiten herunter, entfernt Navigations- sowie Layout-Elemente und erzeugt bereinigte Text-Snapshots für die Bewertung.

## Steps

1. Starten Sie eine Analyse und verfolgen Sie den Fortschritt in der Analysehistorie.
2. Beobachten Sie in der Detailansicht des Laufs den Übergang von Discovery zu Content Extraction.
3. Überwachen Sie den Fortschrittsbalken für abgerufene HTML-Dokumente und HTTP-Statuscodes.
4. Prüfen Sie, ob Verbindungsabbrüche, Weiterleitungen oder fehlerhafte Statuscodes gemeldet werden.
5. Begutachten Sie die extrahierten Textfassungen einzelner Seiten im Recherche-Bereich des Projekts.

## What happens next?

Asynchrone Worker laden das Roh-HTML aller erfassten Projekt-URLs herunter. Die Bereinigungsroutine entfernt Kopfzeilen, Fußbereiche, Navigationsmenüs, Skripte und Werbeblöcke anhand struktureller DOM-Heuristiken. Der verbleibende Haupttext wird in bereinigtes Markdown überführt. GEOlyse generiert kryptografische Hashes für jeden Snapshot, um inhaltliche Änderungen zwischen Läufen zu identifizieren. Zudem werden ausgehende Zitate, Querverweise und verlinkte PDF-Ressourcen für die nächste Stufe indiziert.

## Important notes

- Seiten mit 4xx- oder 5xx-Fehlercodes werden im Protokoll vermerkt und von der KI-Bewertung ausgeschlossen.
- Bei reinen JavaScript-Single-Page-Apps sollte sichergestellt sein, dass wesentliche Inhalte serverseitig ausgeliefert werden.
- Die Extraktion berücksichtigt konfigurierte Anfrage-Verzögerungen, um die Last auf Ihrem Webserver gering zu halten.
- Gespeicherte Inhalts-Snapshots bilden die Grundlage für nachvollziehbare Vergleiche bei späteren Analyseläufen.
