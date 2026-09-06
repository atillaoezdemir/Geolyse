---
id: formal-report-status
version: 1
title: Status der Berichterstellung
locale: de
visibility: authenticated
contexts:
  - projects
  - reports
intents:
  - Berichtsstatus prüfen
  - Fortschritt der Berichterstellung
  - Statuszyklen Prüfbericht
  - wartend wird generiert abgeschlossen
keywords:
  - Berichtsstatus
  - in Warteschlange
  - Generierung
  - abgeschlossen
  - fehlgeschlagen
  - Lebenszyklus
suggested_prompts:
  - "Wie lange dauert die Berichterstellung?"
  - "Was bedeutet der Status 'Wird generiert'?"
actions:
  - open_reports
related_articles:
  - generate-formal-report
  - formal-report-failed
  - formal-report-preview
last_reviewed: 2026-09-05
---

## Short answer

Ein formeller Bericht durchläuft vier definierte Lebenszyklus-Status: In Warteschlange (Queued), Wird generiert (Generating), Abgeschlossen (Completed) oder Fehlgeschlagen (Failed). Der Berichte-Bereich aktualisiert den Status fortlaufend automatisch.

## Steps

1. Starten Sie die Erstellung eines Berichts im Bereich Berichte.
2. Beobachten Sie die Statusanzeige in der Berichtshistorie-Tabelle.
3. Warten Sie, während der Status 'In Warteschlange' oder 'Wird generiert' signalisiert, dass die KI-Synthese arbeitet.
4. Sobald 'Abgeschlossen' erscheint, klicken Sie auf den Eintrag, um die Vorschau oder den PDF-Download zu nutzen.

## What happens next?

Mit Erreichen des Status 'Abgeschlossen' werden Dokumentennummer, Dateiname, Zeitstempel und SHA-256-Prüfsumme dauerhaft hinterlegt. Die Online-Vorschau und die Download-Funktionen stehen sofort zur Verfügung.

## Important notes

- 'In Warteschlange' bedeutet, dass der Syntheseauftrag registriert wurde und auf die Zuweisung eines Worker-Prozesses wartet.
- 'Wird generiert' signalisiert die aktive KI-Formulierung des Narrativs und die Erstellung der PDF-Dateistruktur.
- Tritt ein unerwarteter Fehler auf, wechselt der Status auf 'Fehlgeschlagen', inklusive Diagnosehinweis in der Tabelle.
