---
id: missing-project
version: 1
title: Fehlende Projekte auffinden
locale: de
visibility: authenticated
contexts:
  - projects
intents:
  - fehlendes projekt finden
  - finde mein projekt nicht
  - wo ist mein projekt
  - archiviertes projekt finden
keywords:
  - fehlendes projekt
  - archiviertes projekt
  - statusfilter
  - ausgeblendetes projekt
  - projekt wiederherstellen
  - katalogsuche
suggested_prompts:
  - "Warum erscheint mein Projekt nicht in der Projektliste?"
  - "Wie finde ich ein Projekt, das archiviert wurde?"
actions:
  - open_projects
related_articles:
  - project-list-and-search
  - archive-project
last_reviewed: 2026-09-05
---

## Short answer

Wenn ein Projekt in der Übersicht fehlt, wurde es in der Regel archiviert oder durch einen aktiven Statusfilter ausgeblendet, anstatt gelöscht worden zu sein.

## Steps

1. Öffnen Sie die Ansicht **Projekte** über die primäre Seitenleiste.
2. Löschen Sie eventuell vorhandenen Text im Suchfeld, um den Textfilter zurückzusetzen.
3. Kontrollieren Sie den aktiven Statusfilter; standardmäßig werden häufig nur **Aktive** Projekte eingeblendet.
4. Wählen Sie den Reiter **Alle** oder **Archiviert**, um inaktive und archivierte Einträge anzuzeigen.
5. Erscheint das gesuchte Projekt mit dem Status **Archiviert**, klicken Sie darauf, um es zu öffnen.
6. Navigieren Sie zu den **Projekteinstellungen** und klicken Sie auf **Projekt wiederherstellen**, um es zu reaktivieren.

## What happens next?

Durch Umschalten der Filter werden archivierte Projekte sichtbar. Bei einer Reaktivierung wird das Projekt wieder im aktiven Katalog gelistet, wobei alle früheren Analysedaten erhalten bleiben.

## Important notes

- GEOlyse löscht niemals automatisch Projekte; Daten bleiben dauerhaft gespeichert, bis eine manuelle Löschung bestätigt wird.
- Das Entfernen eines Benchmark-Clusters löscht niemals die zugehörigen Projekte aus dem Katalog.
- Copilot kann Projekte aus Sicherheitsgründen weder selbstständig löschen noch ohne Bestätigung archivieren.
