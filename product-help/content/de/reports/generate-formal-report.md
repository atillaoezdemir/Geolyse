---
id: generate-formal-report
version: 1
title: Formellen Bericht erstellen
locale: de
visibility: authenticated
contexts:
  - projects
  - reports
intents:
  - formellen Bericht erstellen
  - Audit-Bericht generieren
  - Berichterstellung starten
  - Prüfbericht anstoßen
keywords:
  - Bericht erstellen
  - formeller Bericht
  - Sprachauswahl
  - Audit
  - Synthese
  - Generierung
suggested_prompts:
  - "Wie erstelle ich einen formellen Prüfbericht?"
  - "Kann ich einen Bericht aus einem früheren Analyselauf erstellen?"
actions:
  - open_reports
related_articles:
  - formal-report-status
  - formal-report-prerequisites
  - formal-report-language
last_reviewed: 2026-09-05
---

## Short answer

Sie erstellen einen formellen Bericht direkt im Bereich Berichte, indem Sie einen abgeschlossenen Analyselauf auswählen, die Zielsprache (Deutsch oder Englisch) festlegen und die Generierung starten. Die Pipeline erzeugt das Narrativ und rendert das PDF anschließend im Hintergrund.

## Steps

1. Öffnen Sie den Reiter Berichte in Ihrem Projekt.
2. Klicken Sie auf den Button Formellen Bericht erstellen.
3. Wählen Sie im Dialog den gewünschten Quelllauf aus der Liste abgeschlossener Audits.
4. Legen Sie die Zielsprache für das Dokument fest (Deutsch oder Englisch).
5. Klicken Sie auf Generierung starten, um den asynchronen Hintergrundprozess auszulösen.

## What happens next?

In der Berichtshistorie erscheint ein neuer Eintrag mit dem Status 'Wird generiert'. Das System formuliert die Management-Zusammenfassung, berechnet Kriterien-Radare und rendert das PDF. Nach Fertigstellung wechselt der Status auf 'Abgeschlossen'.

## Important notes

- Die Generierung dauert in der Regel zwischen 15 und 45 Sekunden, abhängig von der Auslastung der KI-Schnittstelle.
- Beim Erstellen wird die Website nicht erneut gecrawlt; es werden die bestehenden Snapshots des Laufs ausgewertet.
- Sie können die Ansicht während der Generierung bedenkenlos verlassen; der Vorgang läuft zuverlässig im Hintergrund weiter.
