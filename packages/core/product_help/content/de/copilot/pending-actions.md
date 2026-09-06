---
id: pending-actions
version: 1
title: Funktionsweise ausstehender Aktionen im Copilot
locale: de
visibility: authenticated
contexts:
  - project
  - copilot
intents:
  - ausstehende aktionen copilot
  - aktion aus chat ausführen
  - aktionsfreigabe ablauf
  - analyse vorschlagen
keywords:
  - ausstehende aktionen
  - bestätigung
  - analyse starten
  - aufgabe aktualisieren
  - formaler bericht
  - vorschläge
suggested_prompts:
  - "Was sind ausstehende Aktionen im Copilot?"
  - "Welche Aktionen kann der Copilot vorschlagen und ausführen?"
actions:
  - open_history
  - open_dashboard
related_articles:
  - confirm-or-cancel-action
  - copilot-limitations
  - active-pipeline-run
last_reviewed: 2026-09-05
---

## Short answer
Wenn Sie den Copilot bitten, Änderungen vorzunehmen—wie das Starten einer Analyse oder Aktualisieren einer Empfehlung—erstellt er eine Aktionskarte (Pending Action), die vor der Ausführung Ihre Bestätigung erfordert.

## Steps
1. Formulieren Sie Ihren Arbeitsauftrag im Chat (z. B. „Starte die Analyse für dieses Projekt neu“).
2. Der Copilot prüft die Voraussetzungen und blendet eine Aktionskarte im Chat-Verlauf ein.
3. Kontrollieren Sie die Details der Karte: Aktionstyp, Projekt-ID und betroffene Parameter.
4. Klicken Sie auf Bestätigen, um den Vorgang auszulösen, oder auf Abbrechen, um ihn zu verwerfen.
5. Verfolgen Sie die Live-Aktualisierung des Ausführungsstatus direkt in der Karte.

## What happens next?
Nach der Freigabe führt die Backend-API den Auftrag aus (beispielsweise das Einreihen eines Prefect-Flows) und meldet den Erfolg mit einem Direktlink zur Statusverfolgung im Chat zurück.

## Important notes
Erlaubte Aktionen umfassen: Analysen starten, wiederholen oder abbrechen; Projektstatus ändern; Aufgabenstatus aktualisieren; formale Berichte erzeugen. Destruktive Vorgänge wie das Löschen von Projekten sind prinzipiell ausgeschlossen.
