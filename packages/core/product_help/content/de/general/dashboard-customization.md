---
id: dashboard-customization
version: 1
title: Dashboard-Layouts und Widgets anpassen
locale: de
visibility: authenticated
contexts:
  - global
  - dashboard
intents:
  - dashboard widgets anpassen
  - dashboard anpassen
  - bearbeitungsmodus im dashboard aktivieren
  - dashboard karten in groesse anpassen und verschieben
  - widgets hinzufuegen und entfernen
keywords:
  - anpassung
  - dashboard anpassen
  - bearbeitungsmodus
  - widgets
  - drag and drop
  - groessenaenderung
  - localstorage
  - layout
suggested_prompts:
  - "Wie kann ich Widgets im Dashboard hinzufuegen oder entfernen?"
  - "Wie werden Layout-Aenderungen im Dashboard gespeichert?"
actions:
  - open_dashboard
related_articles:
  - dashboard-overview
  - platform-navigation
last_reviewed: 2026-09-05
---

## Short answer

GEOlyse verfügt über ein flexibles CustomizableDashboard-System, mit dem Administratoren Widget-Auswahl, 2D-Größen und Rasteranordnungen für globale, Projekt- und Benchmark-Ansichten individuell anpassen können.

## Steps

1. Klicken Sie oben rechts im Dashboard auf die Schaltfläche Bearbeitungsmodus.
2. Verschieben Sie Widgets per Drag-and-Drop an die gewünschte Position im Raster.
3. Ändern Sie die 2D-Dimensionen einer Karte durch Ziehen an den Eck- und Randanfassern für Breite und Höhe.
4. Klicken Sie auf Widget hinzufügen, um den Auswahldialog zu öffnen und neue Metrik-, Diagramm- oder Aufgabenkarten einzufügen.
5. Entfernen Sie nicht benötigte Karten über das Mülleimer-Symbol und klicken Sie auf Fertig, um die Bearbeitung abzuschließen.

## What happens next?

Das konfigurierte Layout wird direkt im browserseitigen localStorage gespeichert und bleibt für den jeweiligen Bereich (Global, Projekt oder Benchmark) dauerhaft erhalten.

## Important notes

- Die Layout-Speicherung erfolgt lokal im Browser (localStorage); das Löschen von Websitedaten setzt die Ansicht auf den Standard zurück.
- Jeder Bereich verwaltet ein separates Layout, sodass Projektübersichten unabhängig vom globalen Dashboard gestaltet werden können.
- Über eine Zurücksetzen-Funktion lässt sich die standardmäßige Werksanordnung der Widgets jederzeit wiederherstellen.
