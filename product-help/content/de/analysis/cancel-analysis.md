---
id: cancel-analysis
version: 1
title: Aktive Analyse sicher abbrechen
locale: de
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - Analyse abbrechen
  - Laufende Analyse stoppen
  - Pipelinelauf beenden
  - Analyse sicher abbrechen
keywords:
  - Abbrechen
  - Stoppen
  - Abbruchsicherheit
  - Kooperatives Beenden
  - Lauf beenden
  - Aktiver Lauf
  - Endzustand
suggested_prompts:
  - "Wie breche ich eine aktuell laufende Analyse ab?"
  - "Kann ein laufender Pipelinelauf gefahrlos gestoppt werden?"
actions:
  - open_history
  - open_project_overview
related_articles:
  - active-run-conflict
  - pipeline-status
  - rerun-analysis
last_reviewed: 2026-09-05
---

## Short answer

Sie können einen aktiven Pipelinelauf direkt über die Analysehistorie oder die Detailansicht abbrechen und Hintergrund-Worker sicher stoppen, ohne Projektdaten zu beschädigen.

## Steps

1. Navigieren Sie zur Analysehistorie Ihres Projekts.
2. Suchen Sie den aktiven Lauf mit dem Status Queued oder Running.
3. Klicken Sie auf die Schaltfläche Analyse abbrechen auf der Laufkarte oder in der Detailansicht.
4. Bestätigen Sie den Vorgang im angezeigten Sicherheitsdialog.
5. Überprüfen Sie, dass der Status auf Cancelled wechselt und die Ausführungssperre freigegeben wird.

## What happens next?

GEOlyse sendet ein kooperatives Abbruchsignal an die Prefect-Workflow-Engine. Der zuständige Worker prüft das Signal am nächsten Kontrollpunkt und beendet laufende Downloads oder LLM-Anfragen kontrolliert. Teilweise verarbeitete Daten bereits abgeschlossener Vorstufen werden transaktionssicher gesichert oder als inaktiv markiert, sodass keine Dateninkonsistenzen entstehen. Der Lauf wird als Cancelled markiert, der Zeitstempel gespeichert und die Projektsperre gelöst, sodass sofort ein neuer Lauf gestartet werden kann.

## Important notes

- Nur Läufe im Zustand Queued oder Running können abgebrochen werden; beendete Läufe lassen sich nicht ändern.
- Das Abbrechen ist vollkommen sicher; bestehende GEO-Scores früherer erfolgreicher Läufe bleiben unverändert aktiv.
- Es kann wenige Sekunden dauern, bis Worker laufende Netzwerkverbindungen sauber geschlossen haben.
- Ein abgebrochener Lauf kann nicht fortgesetzt werden; bei Bedarf ist ein vollständiger Neuanlauf (Rerun) zu starten.
