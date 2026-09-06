---
id: project-status
version: 1
title: Projekt-Lebenszyklus-Status
locale: de
visibility: authenticated
contexts:
  - projects
intents:
  - projektstatus verstehen
  - aktiv inaktiv archiviert projekt
  - projektstatus ändern
  - bedeutung projektstatus
keywords:
  - projektstatus
  - aktiv
  - inaktiv
  - archiviert
  - lebenszyklus
  - betriebszustand
suggested_prompts:
  - "Was bedeutet der aktuelle Status meines Projekts?"
  - "Worin liegt der Unterschied zwischen aktiven, inaktiven und archivierten Projekten?"
actions:
  - open_project_settings
  - open_projects
related_articles:
  - archive-project
  - project-status-vs-analysis-status
last_reviewed: 2026-09-05
---

## Short answer

Jedes Projekt befindet sich in einem von drei Lebenszyklus-Zuständen: Aktiv, Inaktiv oder Archiviert. Dieser Status steuert die Durchführbarkeit von Analysen und die Sichtbarkeit im Katalog.

## Steps

1. Rufen Sie **Projekte** auf und wählen Sie das Projekt, um das Status-Badge einzusehen.
2. Wechseln Sie in die **Projekteinstellungen** zum Bereich **Projekt-Lebenszyklus**.
3. Überprüfen Sie den aktuellen Status: **Aktiv** erlaubt Audits, **Inaktiv** pausiert neue Läufe, **Archiviert** schützt Daten schreibgeschützt.
4. Wählen Sie den gewünschten Zielstatus aus den Optionen aus oder nutzen Sie die entsprechende Aktionsschaltfläche.
5. Bestätigen Sie die Statusänderung im Dialogfenster, um den Wechsel zu vollziehen.

## What happens next?

Aktive Projekte können jederzeit neue manuelle oder zeitgesteuerte Analysen starten. Inaktive Projekte behalten alle Dashboards und Daten, blockieren jedoch neue Läufe. Archivierte Projekte werden in Standardansichten ausgeblendet und vor versehentlichen Änderungen geschützt.

## Important notes

- Der Projektstatus ist strikt vom Pipelinestatus einzelner Läufe (wie Wartend, Läuft, Abgeschlossen, Fehlgeschlagen) zu unterscheiden.
- Das Umschalten auf Inaktiv oder Archiviert löscht zu keinem Zeitpunkt historische Daten, Seitenbefunde oder Berichte.
- Sie können archivierte oder inaktive Projekte jederzeit wieder auf Aktiv setzen, um Audits nahtlos fortzusetzen.
