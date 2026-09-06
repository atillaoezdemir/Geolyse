---
id: privacy-and-data-retention
version: 1
title: Datenschutz, Sicherheit und Aufbewahrungsfristen
locale: de
visibility: authenticated
contexts:
  - global
  - account
intents:
  - wie geolyse datenschutz und aufbewahrung handhabt
  - welche daten bei website audits gespeichert werden
  - aufbewahrungsfristen fuer crawl daten und chats
  - dsgvo und datensicherheit fuer institutionen
keywords:
  - datenschutz
  - aufbewahrungsfristen
  - compliance
  - dsgvo
  - bereinigung
  - sicherheit
  - verschluesselung
suggested_prompts:
  - "Welche Daten speichert GEOlyse bei Website-Audits?"
  - "Wie lange bleiben Copilot-Gespraeche und Rohdaten gespeichert?"
actions:
  - open_account
related_articles:
  - account-security
  - data-and-analysis-lifecycle
  - admin-access
last_reviewed: 2026-09-05
---

## Short answer

GEOlyse erfüllt ausnahmslos strenge europäische Datenschutzstandards (DSGVO) und speichert für Analysen ausschließlich frei zugängliche Webinhalte sowie betriebsnotwendige Audit-Metadaten.

## Steps

1. Datenklassifizierung prüfen: GEOlyse erfasst bei Crawls ausschließlich frei über das Web erreichbare HTML-Texte, öffentliche PDF-Dateien und technische Metadaten.
2. Dialogspeicherung nachvollziehen: Alle mit dem Copilot geführten Unterhaltungen verbleiben in der gesicherten lokalen Datenbank und können jederzeit manuell gelöscht werden.
3. Aufbewahrungsfristen verstehen: Automatisierte Bereinigungsflows entfernen temporäre Crawl-Artefakte, OCR-Zwischenspeicher und abgelaufene Sitzungstoken in regelmäßigen Intervallen.
4. Revisionssichere Protokollierung nutzen: Audit-Historien protokollieren abgeschlossene Analyseläufe, historische GEO-Scores und erstellte PDF-Berichte zuverlässig.
5. Vollständige Datenlöschung veranlassen: Beim endgültigen Löschen eines Projekts werden sämtliche zugehörigen Seitenbefunde, PDF-Analysen, Aufgaben und Chat-Verläufe unwiderruflich entfernt.

## What happens next?

Automatisierte Systemroutinen und Hintergrund-Aufgaben sorgen kontinuierlich dafür, dass temporäre Cache-Dateien, Log-Einträge und Berechnungsdaten nach Ablauf der definierten Aufbewahrungsfristen verlässlich gelöscht werden.

## Important notes

- GEOlyse erfasst zu keinem Zeitpunkt persönliche Zugangsdaten Dritter, passwortgeschützte Intranetinhalte oder vertrauliche interne Dokumente.
- Sämtliche Kommunikationskanäle zwischen Benutzeroberfläche, API-Endpunkten und Datenbankdiensten sind durch moderne TLS-Verschlüsselung geschützt.
- Durch das konsequente Single-Admin-Modell sind Risiken einer versehentlichen Datenweitergabe zwischen verschiedenen Mandanten architektonisch vollständig ausgeschlossen.
