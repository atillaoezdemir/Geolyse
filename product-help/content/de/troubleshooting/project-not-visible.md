---
id: project-not-visible
version: 1
title: Auffinden von Projekten, die durch Filter ausgeblendet sind
locale: de
visibility: authenticated
contexts:
  - global
  - projects
intents:
  - projekt nicht sichtbar
  - projekt nicht gefunden
  - fehlendes projekt in liste
  - ausgeblendeter projektfilter
keywords:
  - fehlendes projekt
  - filter
  - archiviert
  - inaktiv
  - suche
  - sichtbarkeit
suggested_prompts:
  - "Warum erscheint mein Projekt nicht in der Projektliste?"
  - "Wie finde ich archivierte oder inaktive Projekte wieder?"
actions:
  - open_projects
related_articles:
  - benchmark-not-loading
  - permission-problem
  - login-problem
last_reviewed: 2026-09-05
---

## Short answer
Projekte verschwinden meist aus der primären Übersicht, wenn aktive Statusfilter (Aktiv, Inaktiv, Archiviert) greifen oder ein eingegebener Suchbegriff den Projektnamen beziehungsweise die hinterlegte Domain ausschließt.

## Steps
1. Öffnen Sie die Projektliste über das linke Hauptmenü Ihres Arbeitsbereichs.
2. Betrachten Sie die interaktiven Statusfilter-Schaltflächen oberhalb der Tabelle (Alle, Aktiv, Inaktiv, Archiviert).
3. Steht der Filter auf Aktiv, klicken Sie auf Alle oder Archiviert, um stillgelegte Webseiten wieder einzublenden.
4. Löschen Sie eventuell vorhandenen Text vollständig aus dem Suchfeld, um Volltextfilterungen aufzuheben.
5. Möchten Sie ein archiviertes Projekt dauerhaft reaktivieren, öffnen Sie dessen Einstellungen und setzen Sie den Status wieder auf Aktiv.

## What happens next?
Durch Auswahl des Filters Alle hebt die Benutzeroberfläche alle Einschränkungen auf und zeigt den vollständigen Projektbestand Ihrer Installation mitsamt aktuellem Lebenszyklusstatus und Notenwerten an.

## Important notes
Projekte werden in GEOlyse nur dann dauerhaft entfernt, wenn ein Administrator sie ausdrücklich über die Schaltfläche Projekt löschen entfernt hat. Finden Sie ein Projekt trotz Filteraufhebung nicht, prüfen Sie, ob Sie mit der korrekten Serverinstanz verbunden sind.
