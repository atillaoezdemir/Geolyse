---
id: archive-project
version: 1
title: Projekte archivieren und wiederherstellen
locale: de
visibility: authenticated
contexts:
  - projects
intents:
  - projekt archivieren
  - archiviertes projekt wiederherstellen
  - projekt dearchivieren
  - projekt ausblenden ohne löschen
keywords:
  - projekt archivieren
  - projekt wiederherstellen
  - dearchivieren
  - schreibgeschützt
  - daten erhalten
  - lebenszyklus
suggested_prompts:
  - "Wie archiviere ich ein Projekt in GEOlyse?"
  - "Wie kann ich ein archiviertes Projekt wiederherstellen?"
actions:
  - open_project_settings
  - open_projects
related_articles:
  - project-status
  - delete-project
last_reviewed: 2026-09-05
---

## Short answer

Das Archivieren versetzt ein Projekt in einen schreibgeschützten Ruhezustand, blendet es aus Standardlisten aus und bewahrt sämtliche historischen Scores, Audits und Berichte vollständig auf.

## Steps

1. Öffnen Sie das betreffende Projekt und wechseln Sie auf den Reiter **Einstellungen**.
2. Scrollen Sie nach unten zum Bereich **Projekt-Lebenszyklus** bzw. zur **Gefahrenzone**.
3. Klicken Sie auf die Schaltfläche **Projekt archivieren**.
4. Bestätigen Sie den Vorgang im angezeigten Sicherheitsdialog.
5. Zur Reaktivierung filtern Sie die Projektliste nach dem Status **Archiviert**, öffnen das Projekt und klicken in den Einstellungen auf **Projekt wiederherstellen**.

## What happens next?

Das Projekt erhält das Status-Badge Archiviert. Es führt keine geplanten Crawls mehr durch und wird aus aktiven Benchmark-Vergleichen ausgeklammert, bleibt jedoch mitsamt allen Detailbefunden, PDF-Analysen und Berichten vollständig lesbar.

## Important notes

- Die Archivierung ist jederzeit verlustfrei umkehrbar und löscht keinerlei Daten aus der Datenbank.
- Es wird dringend empfohlen, inaktive Projekte zu archivieren statt dauerhaft zu löschen, um Audit-Nachweise für Compliance-Zwecke zu erhalten.
- Copilot darf aus Sicherheitsgründen Projekte weder eigenständig archivieren noch löschen.
