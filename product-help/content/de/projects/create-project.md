---
id: create-project
version: 1
title: Neues Projekt erstellen
locale: de
visibility: authenticated
contexts:
  - global
  - projects
intents:
  - projekt erstellen
  - neue website hinzufügen
  - website audit starten
  - domain registrieren
keywords:
  - projekt erstellen
  - neues projekt
  - website registrieren
  - domain einrichten
  - start url
  - audit setup
suggested_prompts:
  - "Wie erstelle ich ein neues Projekt in GEOlyse?"
  - "Welche Angaben sind nötig, um ein Website-Audit zu starten?"
actions:
  - open_create_project
  - open_projects
related_articles:
  - project-required-details
  - url-validation
last_reviewed: 2026-09-05
---

## Short answer

Das Erstellen eines neuen Projekts registriert eine Website in GEOlyse, validiert die kanonische Start-URL und bereitet das System auf automatisierte GEO-Analysen vor.

## Steps

1. Navigieren Sie über die Seitenleiste zum Menüpunkt **Projekte**.
2. Klicken Sie in der oberen Aktionsleiste auf die Schaltfläche **Neues Projekt**.
3. Vergeben Sie einen eindeutigen Projektnamen für die Organisation oder den Webauftritt.
4. Tragen Sie die kanonische Start-URL beginnend mit http:// oder https:// ein.
5. Konfigurieren Sie bei Bedarf optionale Crawl-Parameter wie Seitenlimits oder Pfadfilter.
6. Klicken Sie auf **Projekt erstellen**, um das Projekt zu speichern.

## What happens next?

GEOlyse legt das Projekt mit dem Status Aktiv an und öffnet die Projektübersicht. Dort können Sie die erste Analyse starten, die URL-Erkennung, Textextraktion, PDF-Verarbeitung und KI-Bewertung durchführt.

## Important notes

- Die Start-URL muss öffentlich über HTTP oder HTTPS erreichbar sein und darf keine Parameter oder Dateiendungen enthalten.
- Im Single-Admin-Modell stehen neu angelegte Projekte direkt zentral zur Verfügung.
- Copilot kann Sie bei der Vorbereitung unterstützen, darf jedoch aus Sicherheitsgründen keine Projekte eigenständig anlegen oder löschen.
