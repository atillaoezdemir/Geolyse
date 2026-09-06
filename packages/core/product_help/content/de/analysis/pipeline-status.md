---
id: pipeline-status
version: 1
title: Status der Pipeline-Ausführung verstehen
locale: de
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - Was bedeutet der Pipeline-Status
  - Analysestatus prüfen
  - Status-Badges verstehen
  - Läuft meine Analyse gerade
keywords:
  - Pipelinestatus
  - Status-Badge
  - Ausführungszustand
  - Überwachung
  - Fortschrittsanzeige
  - Heartbeat
suggested_prompts:
  - "Was bedeutet der aktuelle Pipelinestatus?"
  - "Woran erkenne ich, ob eine Analyse noch aktiv läuft?"
actions:
  - open_history
  - open_project_overview
related_articles:
  - queued-running-completed-failed
  - run-detail
  - active-run-conflict
last_reviewed: 2026-09-05
---

## Short answer

Statusindikatoren zeigen den aktuellen Ausführungszustand Ihrer Analysepipelines an, sodass Sie den Fortschritt von der Warteschlange bis zum Abschluss verfolgen können.

## Steps

1. Öffnen Sie Ihr Projekt und prüfen Sie die Statusanzeige im Kopfbereich der Projektübersicht.
2. Wechseln Sie zur Analysehistorie, um die Status-Badges aller Läufe einzusehen.
3. Bewegen Sie den Mauszeiger über ein Badge, um Statusdetails und Zeitstempel abzulesen.
4. Öffnen Sie die Lauf-Detailansicht für eine stufengenaue Statusübersicht.
5. Verfolgen Sie die Farbwechsel der Badges bei Zustandsänderungen der Pipeline.

## What happens next?

Bei jedem Start einer Analyse steuert GEOlyse die Zustandsmaschine der Pipeline in der Datenbank. Die Status-Badges spiegeln die aktuellen Betriebsphasen wider: Queued (Bernstein) signalisiert, dass der Auftrag auf die Zuweisung eines Prefect-Workers wartet. Running (Blau) bedeutet, dass Worker aktiv eine der fünf Phasen ausführen und Heartbeats senden. Completed (Grün) bestätigt den fehlerfreien Abschluss aller Stufen samt Score-Aktualisierung. Failed (Rot) weist auf einen Abbruch durch einen Fehler hin. Cancelled (Grau) kennzeichnet manuell abgebrochene Läufe.

## Important notes

- Ein Hintergrund-Reconciler überwacht Heartbeats der Worker und fängt hängengebliebene Prozesse ab.
- Während ein neuer Lauf aktiv ist, zeigt das Dashboard weiterhin die Metriken des letzten erfolgreichen Laufs.
- Es kann pro Projekt immer nur ein Lauf gleichzeitig im Zustand Queued oder Running sein.
- Farbcodierte Badges ermöglichen eine schnelle Orientierung über den Gesamtzustand aller Projekte.
