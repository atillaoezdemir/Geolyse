---
id: project-status-vs-analysis-status
version: 1
title: Projektstatus vs. Analyse-Pipelinestatus
locale: de
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - unterschied projekt und analysestatus
  - projektstatus vs pipelinestatus
  - warum projekt aktiv aber lauf fehlgeschlagen
  - statusanzeigen verstehen
keywords:
  - projektstatus
  - pipelinestatus
  - aktiv inaktiv archiviert
  - wartend läuft abgeschlossen fehlgeschlagen
  - lebenszyklus vs ausführung
  - statusunterschied
suggested_prompts:
  - "Was ist der Unterschied zwischen Projektstatus und Analysestatus?"
  - "Warum steht mein Projekt auf Aktiv, obwohl der letzte Lauf fehlgeschlagen ist?"
actions:
  - open_projects
  - open_project_overview
related_articles:
  - project-status
  - projects-overview
last_reviewed: 2026-09-05
---

## Short answer

Der Projektstatus beschreibt den administrativen Lebenszyklus (Aktiv, Inaktiv, Archiviert), während der Analysestatus den Ausführungszustand eines Pipeline-Laufs (Wartend, Läuft, Abgeschlossen, Fehlgeschlagen) angibt.

## Steps

1. Prüfen Sie das Badge **Projektstatus** im Projektkatalog oder in den Einstellungen, um die Audit-Bereitschaft zu sehen.
2. Rufen Sie die **Projektübersicht** oder die **Analyse-Historie** auf, um einzelne Durchläufe einzusehen.
3. Kontrollieren Sie den **Pipelinestatus** des letzten Laufs, um die aktuelle Verarbeitungsphase zu prüfen.
4. Zeigt ein Lauf den Status **Fehlgeschlagen**, analysieren Sie die Logs; das Projekt selbst bleibt weiterhin unbeeinträchtigt **Aktiv**.
5. Starten Sie bei Bedarf einen neuen Lauf, ohne Änderungen am Projektstatus vornehmen zu müssen.

## What happens next?

Das Projekt bleibt unabhängig vom Ausgang einzelner Durchläufe aktiv. Sobald ein neuer Lauf erfolgreich abschließt, werden die aktuellen Scores und Empfehlungen auf dem Dashboard aktualisiert.

## Important notes

- Ein fehlgeschlagener Pipeline-Lauf führt niemals dazu, dass ein Projekt deaktiviert oder gelöscht wird.
- Das Ausschließen von URLs verändert den Crawl-Umfang, berührt den Projektstatus jedoch zu keinem Zeitpunkt.
- Das Löschen eines Benchmark-Clusters ändert weder den Projektstatus noch die Analyse-Historie der enthaltenen Projekte.
