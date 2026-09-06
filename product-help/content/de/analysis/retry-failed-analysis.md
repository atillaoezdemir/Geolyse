---
id: retry-failed-analysis
version: 1
title: Fehlgeschlagenen Analyselauf wiederholen
locale: de
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - Fehlgeschlagene Analyse wiederholen
  - Pipeline erneut ausführen
  - Fehlgeschlagenen Lauf fortsetzen
  - Retry vs Rerun
keywords:
  - Wiederholen
  - Fehlgeschlagener Lauf
  - Fortsetzen
  - Backoff
  - Snapshots
  - Temporärer Fehler
  - Retry vs Rerun
suggested_prompts:
  - "Wie wiederhole ich eine fehlgeschlagene Analyse?"
  - "Was ist der Unterschied zwischen Retry und Rerun?"
actions:
  - open_history
  - open_project_overview
related_articles:
  - analysis-failed
  - rerun-analysis
  - pipeline-status
last_reviewed: 2026-09-05
---

## Short answer

Das Wiederholen (Retry) eines fehlgeschlagenen Laufs setzt die Verarbeitung an der Fehlerstelle fort und nutzt bereits gespeicherte Snapshots, um redundantes Crawling zu vermeiden.

## Steps

1. Öffnen Sie die Analysehistorie und wählen Sie den Lauf mit dem Status Failed aus.
2. Prüfen Sie in der Detailansicht die Fehlermeldung und die betroffene Stufe.
3. Beheben Sie externe Fehlerquellen wie Server-Ausfälle oder ungültige API-Schlüssel.
4. Klicken Sie im Kopfbereich der Detailansicht auf die Schaltfläche Analyse wiederholen.
5. Verfolgen Sie den neu gestarteten Durchlauf bei der Abarbeitung der verbleibenden Stufen.

## What happens next?

Das System prüft, ob die Voraussetzungen für einen Retry erfüllt sind und keine Abklingzeit (Backoff) aktiv ist. Es startet einen neuen Ausführungsversuch im Kontext des Projekts. Anders als bei einem vollständigen Rerun greift der Retry auf bereits validierte URLs und intakte Text-Snapshots zurück und setzt direkt an der fehlgeschlagenen Stufe (z. B. PDF-OCR oder LLM-Bewertung) an. Wurden temporäre Netzwerk- oder Ratenprobleme behoben, schließt die Pipeline regulär mit der Synthese ab.

## Important notes

- Bei vorangegangenen Ratenbegrenzungen der KI-Schnittstelle erzwingt das System eine kurze Wartezeit (Backoff).
- Haben sich Inhalte auf Ihrer Website grundlegend geändert, empfiehlt sich ein vollständiger Rerun statt eines Retry.
- Ein Retry ist blockiert, solange ein anderer Lauf für dasselbe Projekt aktiv ausgeführt wird.
- Jeder Wiederholungsversuch wird separat protokolliert, um eine lückenlose Diagnosehistorie zu gewährleisten.
