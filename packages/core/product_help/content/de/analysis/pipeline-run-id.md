---
id: pipeline-run-id
version: 1
title: Auffinden und Nutzen der Pipeline-Lauf-ID (UUID)
locale: de
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - Wo finde ich die Pipeline-Lauf-ID
  - Run-UUID ermitteln
  - Pipeline-Identifikator kopieren
  - Lauf-ID für Support nutzen
keywords:
  - Lauf-ID
  - Pipeline-Run-ID
  - UUID
  - Identifikator
  - Audit-Referenz
  - Fehlerbehebung
  - Telemetrie
suggested_prompts:
  - "Wo finde ich die eindeutige Lauf-ID einer Analyse?"
  - "Wozu wird die Pipeline-Run-UUID bei der Diagnose benötigt?"
actions:
  - open_history
  - contact_support
  - open_project_overview
related_articles:
  - run-detail
  - analysis-history
  - analysis-failed
last_reviewed: 2026-09-05
---

## Short answer

Die Pipeline-Run-ID ist eine eindeutige UUID für jeden Analyselauf, die als zentrale Referenz für Telemetrieabfragen, Protokollanalysen und Fehlerdiagnosen dient.

## Steps

1. Öffnen Sie die Analysehistorie des gewünschten Projekts.
2. Wählen Sie den betreffenden Ausführungseintrag in der Verlaufstabelle aus.
3. Suchen Sie die angezeigte UUID-Zeichenkette in der Spalte Lauf-ID oder im Kopf der Detailansicht.
4. Klicken Sie auf das Kopiersymbol neben der UUID, um den Identifikator in die Zwischenablage zu übernehmen.
5. Nutzen Sie diese UUID bei der Recherche in Systemprotokollen oder für Supportanfragen.

## What happens next?

Beim Start einer Analyse generiert GEOlyse eine eindeutige Version-4-UUID, die alle zugehörigen Datensätze in der Datenbank verankert – von Inhalts-Snapshots und PDF-Dateien bis zu LLM-Bewertungen und Prefect-Workflow-Logs. Die Benutzeroberfläche zeigt diese Kennung in der Historientabelle, in der Detailansicht sowie in Diagnoseberichten an. Anhand der UUID können Administratoren Logdateien filtern, Datenbankeinträge exakt zuordnen oder dem Support präzise Angaben übermitteln.

## Important notes

- Run-IDs sind global eindeutig, permanent unveränderlich und fest mit dem jeweiligen Lauf verknüpft.
- Die Pipeline-Run-ID unterscheidet sich von der Projekt-ID, welche die übergeordnete Website-Instanz definiert.
- Geben Sie bei technischen Rückfragen stets die vollständige 36-stellige UUID an.
- Auch der integrierte Copilot kann den Zustand eines Laufs direkt analysieren, wenn Sie ihm die Run-UUID nennen.
