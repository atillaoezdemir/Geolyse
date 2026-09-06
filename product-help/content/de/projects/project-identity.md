---
id: project-identity
version: 1
title: Projektidentität verwalten
locale: de
visibility: authenticated
contexts:
  - projects
intents:
  - projektidentität verwalten
  - projektnamen ändern
  - projektdomain aktualisieren
  - website umbenennen
keywords:
  - projektidentität
  - projekt umbenennen
  - projektname
  - start-url
  - domain anpassen
  - branding
suggested_prompts:
  - "Wie kann ich ein bestehendes Projekt in GEOlyse umbenennen?"
  - "Kann ich die Start-URL eines bestehenden Projekts aktualisieren?"
actions:
  - open_project_settings
  - open_project_overview
related_articles:
  - project-settings
  - url-validation
last_reviewed: 2026-09-05
---

## Short answer

Die Projektidentität umfasst den frei wählbaren Anzeigenamen, optionale Beschreibungen und die kanonische Start-URL des registrierten Webauftritts.

## Steps

1. Öffnen Sie Ihr Projekt und wechseln Sie auf den Reiter **Einstellungen**.
2. Rufen Sie den oberen Abschnitt **Allgemeine Identität** auf der Seite auf.
3. Ändern Sie das Feld **Projektname**, um Rebrandings, neue Fakultäten oder veränderte Audit-Zwecke abzubilden.
4. Prüfen und bearbeiten Sie das Feld **Kanonische Start-URL**, falls die Domain migriert oder auf HTTPS umgestellt wurde.
5. Ergänzen Sie bei Bedarf organisatorische Notizen für die Dokumentation des Webauftritts.
6. Klicken Sie auf **Projektidentität speichern**, um die Änderungen zu sichern.

## What happens next?

Der neue Name wird umgehend in der Seitennavigation, in formalen Berichten, Benchmark-Tabellen und Dashboard-Widgets systemweit übernommen.

## Important notes

- Eine Namensänderung ist risikofrei und verändert weder historische Analysen noch bestehende GEO-Scores.
- Das Ändern der Start-URL verschiebt den Gültigkeitsbereich des Crawlers für künftige Läufe maßgeblich.
- Auch bei nachträglichen Änderungen muss die Start-URL stets den formalen Validierungsregeln für HTTP oder HTTPS genügen.
