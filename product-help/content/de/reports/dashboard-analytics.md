---
id: dashboard-analytics
version: 1
title: Berichts- und Dashboard-Analysen
locale: de
visibility: authenticated
contexts:
  - projects
  - reports
intents:
  - Dashboard-Analysen aufrufen
  - Berichtswidgets anpassen
  - Score-Verteilungen analysieren
  - Analysekarten konfigurieren
keywords:
  - Analysen
  - anpassbares Dashboard
  - Widgets
  - Score-Verteilung
  - Netzdiagramm
  - Layout-Speicherung
suggested_prompts:
  - "Wie passe ich das Analyse-Dashboard für ein Projekt an?"
  - "Werden angepasste Widget-Layouts automatisch gespeichert?"
actions:
  - open_reports
  - open_geo_score
related_articles:
  - project-score-history
  - reports-overview
  - benchmark-analytics
last_reviewed: 2026-09-05
---

## Short answer

GEOlyse bietet ein anpassbares Analyse-Dashboard auf Basis der CustomizableDashboard-Komponente. Sie können den Bearbeitungsmodus aktivieren, Widgets hinzufügen oder entfernen, Karten zweidimensional skalieren und Layouts speichern.

## Steps

1. Öffnen Sie die Projektübersicht oder die Analysen im Berichte-Bereich.
2. Klicken Sie oben auf Layout bearbeiten, um den Dashboard-Editor zu aktivieren.
3. Öffnen Sie den Widget-Katalog, um Diagramme wie Kriterien-Radar, Score-Verlauf oder Crawl-Geschwindigkeit einzufügen.
4. Verschieben Sie Karten per Drag-and-Drop und ziehen Sie an den Ecken, um die Kartengröße 2D anzupassen.
5. Klicken Sie auf Layout speichern, um den Bearbeitungsmodus zu beenden und das Layout im localStorage zu sichern.

## What happens next?

Ihr individuelles Dashboard wird sofort geladen und bleibt bei jedem erneuten Aufruf im selben Browser erhalten. Die Widgets aktualisieren ihre Messwerte bei jedem neuen Analyselauf automatisch.

## Important notes

- Die Speicherung erfolgt im lokalen Browserspeicher (localStorage); ein Browserwechsel lädt das Standardlayout.
- Zu den Kernwidgets gehören das Kriterien-Radar der sechs Kriterien, Seitenbewertungsverteilungen und Maßnahmen-Fortschritte.
- Über die Schaltfläche Auf Standard zurücksetzen können Sie die ursprüngliche Anordnung jederzeit wiederherstellen.
