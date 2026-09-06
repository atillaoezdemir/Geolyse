---
id: queued-running-completed-failed
version: 1
title: "Pipelinestati: Queued, Running, Completed und Failed"
locale: de
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - Definition der Pipelinestati
  - Queued Running Completed Failed
  - Statusübergänge der Analyse
  - Bedeutung der Analysestati
keywords:
  - Queued
  - Running
  - Completed
  - Failed
  - Cancelled
  - Statusübergänge
  - Lebenszyklus
suggested_prompts:
  - "Was bedeuten die verschiedenen Pipelinestati?"
  - "Wie wechselt ein Lauf von Queued zu Completed oder Failed?"
actions:
  - open_history
  - open_project_overview
related_articles:
  - pipeline-status
  - analysis-failed
  - cancel-analysis
last_reviewed: 2026-09-05
---

## Short answer

GEOlyse-Pipelines durchlaufen fünf definierte Lebenszyklus-Zustände: Queued, Running, Completed, Failed und Cancelled, die Ausführung und Datenintegrität regeln.

## Steps

1. Starten Sie eine Analyse und beobachten Sie den initialen Status Queued in der Historie.
2. Registrieren Sie den Wechsel zu Running, sobald ein Prefect-Worker den Job übernimmt.
3. Verfolgen Sie den Stufenfortschritt in der Detailansicht, während der Lauf aktiv ist.
4. Prüfen Sie den finalen Endzustand: Completed bei Erfolg oder Failed bei einem Fehler.
5. Sichten Sie den archivierten Eintrag, der dauerhaft mit seinem Endstatus gekennzeichnet bleibt.

## What happens next?

Die Statuswechsel folgen strengen Integritätsregeln: Queued wird sofort beim Anstoßen vergeben und sperrt das Projekt gegen Doppelstarts. Running wird aktiv, wenn der Worker den Prozess startet, Heartbeats sendet und die fünf Phasen abarbeitet. Completed bestätigt, dass alle Stufen fehlerfrei abgeschlossen, neue Scores gespeichert und die Sperre aufgehoben wurden. Failed dokumentiert einen vorzeitigen Abbruch durch Netzwerk-, Parser- oder API-Fehler mit vollständigen Fehlerdaten. Cancelled belegt einen manuellen Abbruch mit sicherem Herunterfahren der Worker.

## Important notes

- Endzustände (Completed, Failed, Cancelled) sind unveränderlich und schließen den Lauf dauerhaft ab.
- Die Ausführungssperre des Projekts wird erst beim Erreichen eines Endzustands wieder freigegeben.
- Der Retry eines fehlgeschlagenen Laufs überschreibt keine Altdaten, sondern initiiert einen neuen Versuch.
- Automatische Reconciler-Prozesse erkennen abgestürzte Worker und setzen verwaiste Läufe auf Failed.
