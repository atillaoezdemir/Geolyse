---
id: contact-support
version: 1
title: Eskalation technischer Probleme und Kontaktaufnahme mit dem Support
locale: de
visibility: authenticated
contexts:
  - global
  - account
intents:
  - support kontaktieren
  - technisches problem eskalieren
  - fehler melden
  - plattformhilfe anfordern
keywords:
  - support
  - eskalation
  - fehlerbericht
  - lauf-id
  - logs
  - systemadministrator
suggested_prompts:
  - "Wie eskaliere ich ein unlösbares Problem an den Support?"
  - "Welche Angaben werden für eine Supportmeldung benötigt?"
actions:
  - contact_support
  - open_history
related_articles:
  - analysis-failed
  - login-problem
  - slow-analysis
last_reviewed: 2026-09-05
---

## Short answer
Treten wiederholte Pipeline-Abbrüche, Datenbankfehler oder Serverprobleme auf, die sich nicht über das Handbuch lösen lassen, eskalieren Sie den Vorfall mit aussagekräftigen Diagnosedaten an Ihren Systemadministrator.

## Steps
1. Öffnen Sie die betroffene Ansicht (beispielsweise den Analyse-Verlauf oder KI-Pipeline-Admin).
2. Kopieren Sie die betreffende Pipeline-Run-UUID oder den angezeigten Fehlercode in die Zwischenablage.
3. Erstellen Sie einen aussagekräftigen Screenshot der Fehlermeldung oder des fehlerhaften Statusabzeichens.
4. Notieren Sie die genauen Bedienschritte, die zu dem beobachteten Fehlverhalten geführt haben.
5. Wenden Sie sich über das vorgesehene Ticketsystem Ihrer Organisation an Ihren Administrator oder den technischen Support.
6. Fügen Sie die Run-UUID, Screenshots und Ihre Fehlerbeschreibung der Meldung bei.

## What happens next?
Der Administrator analysiert die Server-Logs, Docker-Container und Prefect-Worker-Queues, um die Ursache im Backend oder der Systeminfrastruktur gezielt zu beheben.

## Important notes
Geben Sie bei Problemen mit Analysen stets die eindeutige Pipeline-Run-UUID an. Anhand dieser Kennung können Administratoren die exakten Fehlerprotokolle im Backend sofort aufrufen, ohne betroffene Projekte mühsam suchen zu müssen.
