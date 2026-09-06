---
id: crawl-limits
version: 1
title: Crawl-Limits festlegen
locale: de
visibility: authenticated
contexts:
  - urls
  - projects
intents:
  - crawl-limits verwalten
  - maximale urls pro lauf festlegen
  - seitenlimit konfigurieren
  - crawler budget anpassen
keywords:
  - crawl-limits
  - maximale urls
  - seitenlimit
  - crawler-budget
  - crawl-kontingent
  - pipeline-limits
suggested_prompts:
  - "Wie viele URLs kann GEOlyse maximal in einem Durchlauf analysieren?"
  - "Wie passe ich das Seitenlimit für ein Projekt-Audit an?"
actions:
  - open_project_settings
related_articles:
  - crawl-depth
  - project-settings
last_reviewed: 2026-09-05
---

## Short answer

Crawl-Limits legen fest, wie viele Webseiten und PDF-Dokumente GEOlyse während eines einzelnen Analyse-Durchlaufs maximal abrufen und auswerten darf.

## Steps

1. Öffnen Sie die **Projekteinstellungen** und gehen Sie zum Abschnitt **Crawl-Parameter**.
2. Suchen Sie das Feld **Maximale URLs pro Lauf**.
3. Tragen Sie das gewünschte Limit ein (z. B. 50 für schnelle Tests oder 500 für umfassende Audits).
4. Definieren Sie bei Bedarf Höchstgrenzen für verknüpfte PDF-Dokumente und Netzwerk-Timeouts.
5. Stimmen Sie das Seitenlimit mit der konfigurierten Crawl-Tiefe ab, um das Audit zu optimieren.
6. Klicken Sie auf **Änderungen speichern**, um die Limits für künftige Läufe zu übernehmen.

## What happens next?

Erreicht der Lauf das definierte URL-Limit, wird die Discovery-Phase geordnet beendet. Überschüssige gefundene URLs verbleiben im Speicher für zukünftige Durchläufe.

## Important notes

- Niedrigere Limits verkürzen die Gesamtlaufzeit und sparen Rechen- sowie KI-Ressourcen.
- Höhere Limits ermöglichen eine umfassendere Bewertung nach den sechs kanonischen Kriterien auf großen Portalen.
- Das Ändern von Limits hat keinerlei löschende Wirkung auf bestehende Projektdaten oder Berichte.
