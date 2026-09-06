---
id: project-overview
version: 1
title: Projekt-Dashboard Übersicht
locale: de
visibility: authenticated
contexts:
  - projects
intents:
  - projekt dashboard aufrufen
  - projektübersicht ansehen
  - projektmetriken prüfen
  - geo score im projekt prüfen
keywords:
  - projekt-dashboard
  - übersicht
  - anpassbare widgets
  - score-karte
  - kanonische kriterien
  - bearbeitungsmodus
suggested_prompts:
  - "Welche Metriken zeigt das Projekt-Dashboard an?"
  - "Wie kann ich die Widgets auf meinem Projekt-Dashboard anpassen?"
actions:
  - open_project_overview
  - open_project_settings
related_articles:
  - projects-overview
  - project-settings
last_reviewed: 2026-09-05
---

## Short answer

Die Projektübersicht ist das zentrale Dashboard einer Website und visualisiert den Gesamt-GEO-Score, die sechs kanonischen Kriterien, Crawl-Zahlen und anpassbare Widgets.

## Steps

1. Rufen Sie den Bereich **Projekte** auf und wählen Sie die gewünschte Website aus.
2. Betrachten Sie die Hauptkarte mit dem berechneten GEO-Gesamt-Score (0–100) und der Einstufung.
3. Prüfen Sie die Auswertungen zu den sechs Kriterien: Coverage, Evidence, Coherence, Clarity, Authority und Citation.
4. Überblicken Sie Kennzahlen zu erkannten URLs, analysierten Seiten, PDFs und offenen Empfehlungen.
5. Klicken Sie auf **Dashboard anpassen**, um Widgets per Drag-and-Drop zu verschieben, zu skalieren oder hinzuzufügen.
6. Wählen Sie **Fertig**, um den Bearbeitungsmodus zu beenden und das Layout zu sichern.

## What happens next?

Ihre individuellen Widget-Anordnungen werden automatisch im LocalStorage des Browsers gespeichert. Von diesem Dashboard aus können Sie direkt neue Analysen starten oder zu den Recherche-Ergebnissen wechseln.

## Important notes

- Alle Metriken basieren auf den Ergebnissen des zuletzt erfolgreich abgeschlossenen Pipeline-Laufs.
- Läuft gerade eine Analyse, informiert ein Banner in Echtzeit über die aktuelle Verarbeitungsphase.
- Dashboard-Anpassungen betreffen die lokale Darstellung im Browser und verändern keine Backend-Einstellungen.
