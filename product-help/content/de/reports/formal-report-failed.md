---
id: formal-report-failed
version: 1
title: Fehlerbehebung bei fehlgeschlagenen Berichten
locale: de
visibility: authenticated
contexts:
  - projects
  - reports
intents:
  - Berichterstellung fehlgeschlagen
  - Prüfbericht Fehler beheben
  - fehlgeschlagenen Bericht wiederholen
  - Berichtsprobleme lösen
keywords:
  - fehlgeschlagener Bericht
  - Fehlerbehebung
  - Generierung wiederholen
  - Rate-Limit
  - Zeitüberschreitung
  - Diagnose
suggested_prompts:
  - "Warum ist die Berichterstellung fehlgeschlagen?"
  - "Wie kann ich die Erstellung eines Berichts wiederholen?"
actions:
  - open_reports
related_articles:
  - formal-report-status
  - generate-formal-report
  - formal-report-prerequisites
last_reviewed: 2026-09-05
---

## Short answer

Schlägt eine Berichterstellung fehl, wird der Status auf 'Fehlgeschlagen' gesetzt. Häufige Ursachen sind temporäre Rate-Limits der KI-Schnittstelle, Verbindungsabbrüche oder unvollständige Synthesedaten des Quelllaufs. Sie können den Vorgang jederzeit neu anstoßen.

## Steps

1. Suchen Sie den fehlgeschlagenen Eintrag in der Tabelle des Berichte-Bereichs.
2. Bewegen Sie den Mauszeiger über das Fehlersymbol oder öffnen Sie das Protokoll zur Ursachenprüfung.
3. Stellen Sie sicher, dass der zugrundeliegende Analyselauf valide Score-Daten aufweist.
4. Klicken Sie erneut auf Formellen Bericht erstellen, um einen neuen Versuch zu starten.

## What happens next?

Ein neuer Syntheseauftrag wird an das System übermittelt. Temporäre Verbindungsprobleme oder API-Auslastungen haben sich beim zweiten Versuch meist bereits normalisiert.

## Important notes

- Fehlgeschlagene Berichte bleiben als Protokolleintrag sichtbar und beeinträchtigen frühere erfolgreiche Berichte nicht.
- War der Quelllauf unvollständig oder beschädigt, sollte zunächst eine neue Projektanalyse gestartet werden.
- Copilot kann keine externen Schnittstellenausfälle beheben, Ihnen aber bestätigen, ob die Pipeline regulär erreichbar ist.
