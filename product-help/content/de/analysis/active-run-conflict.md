---
id: active-run-conflict
version: 1
title: Konflikte durch aktive Läufe und Nebenläufigkeitsschutz
locale: de
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - Konflikt durch aktiven Lauf
  - Analyse kann nicht gestartet werden
  - Parallele Läufe blockiert
  - Fehler aktiver Lauf existiert
keywords:
  - Konflikt
  - Aktiver Lauf
  - Nebenläufigkeit
  - 409 Konflikt
  - Singleton-Lauf
  - Sperre
  - Gleichzeitigkeit
suggested_prompts:
  - "Warum kann ich keine zweite Analyse starten?"
  - "Wie verhindert GEOlyse parallele Läufe auf demselben Projekt?"
actions:
  - open_history
  - open_project_overview
related_articles:
  - cancel-analysis
  - start-analysis
  - pipeline-status
last_reviewed: 2026-09-05
---

## Short answer

GEOlyse erlaubt pro Projekt stets nur einen aktiven Analyselauf und blockiert Neubestellungen mit einem 409-Konflikt, solange ein Lauf im Zustand Queued oder Running ist.

## Steps

1. Beim Versuch, eine Analyse während eines laufenden Audits zu starten, erscheint ein Hinweisfenster.
2. Navigieren Sie zur Analysehistorie, um den aktuell ausgeführten Lauf zu lokalisieren.
3. Prüfen Sie das Status-Badge, um zu sehen, ob der Lauf wartet (Queued) oder arbeitet (Running).
4. Warten Sie, bis der laufende Prozess einen Endzustand (Completed, Failed oder Cancelled) erreicht.
5. Wurde der Lauf irrtümlich gestartet, betätigen Sie Analyse abbrechen, um die Sperre sofort aufzuheben.

## What happens next?

Beim Eingang einer Startanforderung prüft das System, ob für die Projekt-ID bereits ein nicht abgeschlossener Lauf vorliegt. Ist dies der Fall, gibt die API einen ActivePipelineRunConflictError (HTTP 409 Conflict) mit Angaben zum aktiven Lauf zurück. Dieses Singleton-Prinzip verhindert konkurrierende Schreibzugriffe auf dieselben Tabellen, schützt Ihren Webserver vor doppelter Crawler-Last und sichert die Datenintegrität. Sobald der Lauf beendet oder abgebrochen wird, wird die Sperre automatisch gelöst.

## Important notes

- Die Sperre gilt strikt pro Projekt; Analysen verschiedener Projekte können parallel nebeneinander ausgeführt werden.
- Bei unerwarteten Serverabbrüchen setzt ein automatischer Reconciler verwaiste Läufe zurück, um Sperren zu lösen.
- Versuche, über direkte API-Aufrufe parallele Läufe zu erzwingen, werden serverseitig zuverlässig abgewiesen.
- Nach einem manuellen Abbruch wird die Ausführungssperre binnen weniger Sekunden wieder freigegeben.
