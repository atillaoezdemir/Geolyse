---
id: export-report-data
version: 1
title: Audit-Daten exportieren (CSV und JSON)
locale: de
visibility: authenticated
contexts:
  - projects
  - reports
intents:
  - Rohdaten exportieren
  - CSV-Score-Daten herunterladen
  - JSON-Befunde exportieren
  - Evaluationsdaten ausleiten
keywords:
  - Daten exportieren
  - CSV-Export
  - JSON-Export
  - Rohdaten
  - Seitenbefunde
  - Datenanalyse
suggested_prompts:
  - "Wie kann ich Audit-Daten als CSV oder Excel exportieren?"
  - "Welche Dateiformate stehen für Datenexporte bereit?"
actions:
  - open_reports
related_articles:
  - reports-overview
  - download-formal-report
  - share-results
last_reviewed: 2026-09-05
---

## Short answer

GEOlyse ermöglicht den flexiblen Export strukturierter Audit-Daten in den Standardformaten CSV und JSON über den Bereich Berichte. Die exportierten Datensätze umfassen Gesamt-Scores, Teilwerte aller sechs kanonischen Kriterien, detaillierte Seitenbefunde sowie priorisierte Aufgabenempfehlungen für externe Analysen.

## Steps

1. Navigieren Sie zum Bereich Berichte Ihres Projekts in der oberen Navigationsleiste.
2. Scrollen Sie nach unten zum Abschnitt Datenexporte.
3. Wählen Sie den gewünschten Exporttyp: Score-Zusammenfassung (CSV), Seitenbefunde (CSV) oder Vollständiger Snapshot (JSON).
4. Klicken Sie auf die Schaltfläche Exportieren, um die generierte Datei direkt im Browser herunterzuladen.
5. Öffnen Sie die Datei in Tabellenkalkulationen oder importieren Sie die Daten in Ihr universitäres Reporting.

## What happens next?

Die heruntergeladene CSV-Datei kann unmittelbar in Microsoft Excel, Google Sheets oder universitären BI-Werkzeugen weiterverarbeitet werden. JSON-Exporte bieten den vollständigen semantischen Auswertungsbaum samt Belegzitaten für automatisierte Auswertungen und Archivierung.

## Important notes

- CSV-Dateien sind standardmäßig mit UTF-8-Zeichenkodierung formatiert, um deutsche Umlaute fehlerfrei darzustellen.
- Die Exporte beziehen sich auf den jüngsten abgeschlossenen Analyselauf, sofern kein älterer Lauf gewählt wurde.
- Exportierte Dateien enthalten keinerlei Passwörter, Sitzungstoken oder vertrauliche API-Schlüssel.
- Exportdaten erleichtern die Übergabe technischer Befunde an externe Webagenturen und IT-Dienstleister.
