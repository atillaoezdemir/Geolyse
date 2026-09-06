---
id: analysis-failed
version: 1
title: Ursachen und Behebung fehlgeschlagener Analysen
locale: de
visibility: authenticated
contexts:
  - projects
  - analysis
  - troubleshooting
intents:
  - Analyse fehlgeschlagen
  - Warum ist die Analyse abgebrochen
  - Fehlerursache diagnostizieren
  - Lauf-Fehler beheben
keywords:
  - Fehlgeschlagen
  - Pipelinefehler
  - Netzwerk-Timeout
  - Crawler-Fehler
  - LLM-Fehler
  - Diagnose
  - Fehlerbehebung
suggested_prompts:
  - "Warum ist meine Analyse fehlgeschlagen und wie behebe ich das?"
  - "Wo finde ich Fehlermeldungen zu einem abgebrochenen Lauf?"
actions:
  - open_history
  - contact_support
  - open_project_overview
related_articles:
  - retry-failed-analysis
  - run-detail
  - queued-running-completed-failed
last_reviewed: 2026-09-05
---

## Short answer

Schlägt eine Analyse fehl, stoppt GEOlyse den Lauf kontrolliert, protokolliert Fehlerursachen und erhält bestehende Projektergebnisse für eine gezielte Diagnose und Wiederholung.

## Steps

1. Öffnen Sie die Analysehistorie und wählen Sie den mit Failed markierten Eintrag aus.
2. Klicken Sie auf den Eintrag, um die Diagnoseinformationen in der Detailansicht zu öffnen.
3. Ermitteln Sie die Stufe, in der der Abbruch aufgetreten ist (z. B. Discovery oder LLM-Bewertung).
4. Lesen Sie die bereinigte Fehlerursache und den Ausnahmetyp auf der entsprechenden Phasenkarte ab.
5. Beheben Sie die Ursache (z. B. Server-Firewalls oder API-Schlüssel) und klicken Sie auf Analyse wiederholen.

## What happens next?

Tritt ein unbehebbarer Fehler auf – etwa ein Verbindungs-Timeout, eine unlesbare Sitemap, ein OCR-Fehler oder eine Nicht-Erreichbarkeit des Sprachmodells – setzt die Pipeline die betroffene Stufe und den Gesamtlauf auf Failed. Das System erfasst Fehlercodes und Diagnose-Zeitstempel und beendet die Worker ordnungsgemäß. Bisherige Scores und Empfehlungen früherer erfolgreicher Läufe bleiben vollständig erhalten. Nach Behebung des Problems kann der Lauf per Retry fortgesetzt oder neu gestartet werden.

## Important notes

- Ein fehlgeschlagener Lauf überschreibt oder beschädigt niemals gültige Ergebnisse früherer Audits.
- Typische Auslöser sind Server-Ausfälle der Zielseite, strenge WAF-Sperren oder erschöpfte KI-Kontingente.
- Die Detailansicht bereinigt sensible Systemdaten und schützt interne Zugangsdaten in Protokollen.
- Bleibt der Fehler nach wiederholten Versuchen bestehen, wenden Sie sich mit der Run-UUID an den Support.
