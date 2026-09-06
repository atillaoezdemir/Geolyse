---
id: projects-overview
version: 1
title: Projektübersicht und Katalog
locale: de
visibility: authenticated
contexts:
  - global
  - projects
intents:
  - projekte ansehen
  - projektkatalog verwalten
  - websites durchsuchen
  - alle projekte aufrufen
keywords:
  - projektübersicht
  - katalog
  - websites
  - aktive projekte
  - projektliste
  - audit-bereich
suggested_prompts:
  - "Wo sehe ich alle konfigurierten Projekte in GEOlyse?"
  - "Wie ist der Projektkatalog strukturiert?"
actions:
  - open_projects
  - open_create_project
related_articles:
  - create-project
  - project-list-and-search
last_reviewed: 2026-09-05
---

## Short answer

Der Projektkatalog ist das zentrale Verzeichnis aller in GEOlyse eingerichteten Websites und zeigt Status-Badges, aktuelle GEO-Scores sowie direkte Einstiegspunkte für Audits an.

## Steps

1. Wählen Sie in der Hauptnavigation der Seitenleiste den Eintrag **Projekte** aus.
2. Prüfen Sie die tabellarische oder kartenbasierte Übersicht aller registrierten Webauftritte.
3. Nutzen Sie die Statusfilter, um gezielt zwischen aktiven, inaktiven oder archivierten Projekten zu wechseln.
4. Klicken Sie auf eine Projektzeile oder eine Karte, um das jeweilige Projekt-Dashboard zu öffnen.
5. Klicken Sie auf die Schaltfläche **Neues Projekt**, um eine neue Domain zur Analyse hinzuzufügen.

## What happens next?

Das Auswählen eines Projekts führt Sie direkt in die Projektübersicht mit detaillierten Radar-Diagrammen zu den sechs Kriterien, Crawl-Historien und Handlungsempfehlungen. Beim Anlegen eines neuen Projekts werden Sie zur Eingabe der Start-URL und grundlegender Crawl-Parameter geleitet.

## Important notes

- Jedes Projekt repräsentiert eine eigenständige Website, die nach den sechs kanonischen Kriterien bewertet wird.
- Im Single-Admin-Modell von GEOlyse werden alle Projekte zentral verwaltet, ohne Aufteilung in Mandanten-Workspaces.
- Das Löschen eines Benchmark-Clusters löscht niemals die darin enthaltenen Projekte; die Projektdaten bleiben vollständig erhalten.
