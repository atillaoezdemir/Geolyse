---
id: no-results-yet
version: 1
title: Projekte ohne bisherige Analyseergebnisse
locale: de
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - Noch keine Ergebnisse vorhanden
  - Leere Projektübersicht
  - Warum fehlen Scores
  - Erste Analyse für neues Projekt
keywords:
  - Keine Ergebnisse
  - Initialzustand
  - Erstaudit
  - Ausstehender Scan
  - Neues Projekt
  - Erster Lauf
  - Unbewertet
suggested_prompts:
  - "Warum zeigt mein Projekt noch keine GEO-Scores oder Empfehlungen?"
  - "Wie erzeuge ich erste Ergebnisse für ein neues Projekt?"
actions:
  - start_analysis
  - open_project_overview
  - open_history
related_articles:
  - start-analysis
  - analysis-overview
  - analysis-duration
last_reviewed: 2026-09-05
---

## Short answer

Ein neu angelegtes Projekt zeigt leere Score-Karten und Platzhalter, bis Sie den ersten automatisierten Analyse-Durchlauf manuell anstoßen und abschließen.

## Steps

1. Öffnen Sie Ihr neu erstelltes Projekt über die Projektliste in der Hauptnavigation.
2. Beachten Sie den Hinweistext in der Projektübersicht, dass noch kein Audit vorliegt.
3. Klicken Sie im oberen Aktionsbereich auf Analyse starten, um den Erst-Scan einzuleiten.
4. Wechseln Sie in die Analysehistorie und verfolgen Sie die fünf Ausführungsstufen live.
5. Kehren Sie nach Abschluss des Laufs zur Projektübersicht zurück, um Ihre Basiswerte einzusehen.

## What happens next?

Da GEOlyse reale Inhalts-Snapshots und multikriterielle Auswertungen benötigt, verbleiben alle Score-Widgets zunächst im Ausgangszustand. Nach dem Start erfasst die Pipeline alle Ziel-URLs, liest Text- und PDF-Dateien ein, bewertet die Inhalte per KI und führt eine Synthese durch. Sobald der Status Completed erreicht ist, füllen sich die Dashboards, Kriterien-Scores und Empfehlungslisten mit Ihren ersten offiziellen Analyseergebnissen.

## Important notes

- Das Anlegen eines Projekts startet nicht automatisch ein Audit; der Erstlauf muss aktiv ausgelöst werden.
- Platzhalter in den Bereichen Recherche und Empfehlungen verschwinden automatisch nach dem ersten Durchlauf.
- Der allererste Analyselauf bildet die fundamentale Baseline für alle zukünftigen Trend- und Score-Vergleiche.
- Schlägt der Erstlauf fehl, prüfen Sie die Erreichbarkeit der Ziel-URL sowie robots.txt- und Host-Einstellungen.
