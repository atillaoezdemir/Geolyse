---
id: page-findings-overview
version: 1
title: Seiten-Befunde Übersicht
locale: de
visibility: authenticated
contexts:
- projects
- research
intents:
- gecrawlte seiten anzeigen
- seiten audit scores prüfen
- projekt webseiten filtern
- tabelle der seitenbefunde einsehen
keywords:
- seitenbefunde
- gecrawlte urls
- seiten scores
- http status
- wortanzahl
- audit tabelle
suggested_prompts:
- Wo sehe ich die Liste aller geprüften Seiten?
- Wie sortiere ich Seiten nach dem GEO-Score im Research?
actions:
- open_research
related_articles:
- page-detail
- page-audit-signals
- page-score
last_reviewed: '2026-09-05'
---

## Short answer

Die Übersicht der Seiten-Befunde bietet eine tabellarische Gesamtschau aller im Audit gecrawlten und analysierten HTML-Seiten mit Angabe von HTTP-Statuscodes, Wortanzahlen, Inhaltstypen und individuellen GEO-Scores.

## Steps

1. Navigieren Sie innerhalb Ihres aktiven Projekts über das Menü direkt zum Bereich Research.
2. Wählen Sie den Reiter Seiten-Befunde, um die vollständige Tabelle aller geprüften HTML-Seiten aufzurufen.
3. Nutzen Sie die Suchleiste, um gezielt nach URL-Pfaden, Studiengangsbezeichnungen oder Fakultäten zu filtern.
4. Klicken Sie auf Spaltenköpfe wie GEO-Score, Wortanzahl oder HTTP-Status, um die Tabelle nach Bedarf zu sortieren.
5. Wählen Sie eine beliebige Tabellenzeile aus, um die detaillierte Einzelprüfung der jeweiligen Seite zu öffnen.

## What happens next?

Beim Klick auf eine Zeile öffnet sich das Seitendetail mit Kriterienwerten, Maschinenlesbarkeitssignalen, Faktenbelegen und allen von dieser Seite ausgehenden PDF-Verlinkungen.

## Important notes

- Nur erfolgreich abgerufene HTML-Seiten werden aufgeführt; ausgeschlossene URLs werden im URL-Umfang verwaltet.
- Seiten mit HTTP-Fehlercodes (wie 404 oder 500) sind markiert, um defekte interne Links schnell zu erkennen.
- Zentrale akademische Zielseiten für Studiengänge und Zulassungsordnungen sollten vorrangig geprüft werden.
