---
id: analysis-run-failed
version: 1
title: Diagnose und Behebung fehlgeschlagener Analyseläufe
locale: de
visibility: authenticated
contexts:
  - project
  - analysis
intents:
  - analyse fehlgeschlagen
  - pipeline-lauf fehler
  - fehlgeschlagenen audit beheben
  - analysefehler diagnostizieren
keywords:
  - analyse fehlgeschlagen
  - fehler
  - pipeline-lauf
  - stufenfehler
  - wiederholen
  - prefect
suggested_prompts:
  - "Warum ist meine Projektanalyse fehlgeschlagen?"
  - "Wie starte ich einen fehlgeschlagenen Analyselauf erneut?"
actions:
  - open_history
  - contact_support
related_articles:
  - active-pipeline-run
  - slow-analysis
  - contact-support
last_reviewed: 2026-09-05
---

## Short answer
Ein Analyselauf schlägt fehl, wenn in einer der fünf Pipeline-Stufen ein nicht behebbarer Fehler auftritt, beispielsweise durch eine unerreichbare Ziel-Domain, wiederholte Timeouts oder LLM-Ratenbegrenzungen.

## Steps
1. Öffnen Sie den Reiter Analyse-Verlauf in Ihrem Projekt über das linke Menü.
2. Wählen Sie den Lauf aus, der mit dem roten Statusabzeichen Fehlgeschlagen markiert ist.
3. Prüfen Sie die Stufenübersicht, um die fehlerhafte Phase zu identifizieren (Discovery, Extraktion, PDF-Verarbeitung, LLM-Evaluation oder Synthese).
4. Lesen Sie im Fehlerprotokoll unterhalb der Stufenanzeige die genauen Fehlerursachen und HTTP-Statuscodes ab.
5. Handelt es sich um ein vorübergehendes Verbindungsproblem, klicken Sie oben rechts auf Lauf wiederholen.

## What happens next?
Das System reiht einen neuen Ausführungsauftrag in die Prefect-Warteschlange ein. Gültige Zwischenergebnisse vorangegangener Schritte können je nach Cache-Einstellung wiederverwendet werden, was die Laufzeit verkürzt.

## Important notes
Häufige Ursachen sind Web-Application-Firewalls (HTTP 403), fehlerhafte XML-Sitemaps oder unlesbare PDF-Binärdateien. Tritt der Fehler wiederholt auf, prüfen Sie die Erreichbarkeit mit Site-Fetch-Admin oder kontaktieren Sie den Support unter Angabe der Pipeline-Run-UUID.
