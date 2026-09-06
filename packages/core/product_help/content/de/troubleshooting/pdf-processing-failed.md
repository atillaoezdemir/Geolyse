---
id: pdf-processing-failed
version: 1
title: Umgang mit unlesbaren und fehlerhaften PDF-Dokumenten
locale: de
visibility: authenticated
contexts:
  - project
  - research
intents:
  - pdf verarbeitung fehlgeschlagen
  - unlesbares pdf dokument
  - beschädigte pdf datei
  - pdf ocr fehler
keywords:
  - pdf
  - fehlgeschlagen
  - beschädigt
  - passwortgeschützt
  - ocr
  - parsing
suggested_prompts:
  - "Warum schlägt die Verarbeitung bestimmter PDF-Dokumente fehl?"
  - "Wie behebe ich Probleme mit unlesbaren oder passwortgeschützten PDFs?"
actions:
  - open_research
  - open_ai_pipeline_admin
related_articles:
  - slow-analysis
  - analysis-failed
  - content-types-and-criteria
last_reviewed: 2026-09-05
---

## Short answer
Einzelne PDF-Dokumente schlagen in Stufe 3 fehl, wenn sie passwortgeschützt sind, beschädigte Binärstrukturen aufweisen oder aus reinen Bildscans bestehen, während die optische Zeichenerkennung (OCR) deaktiviert ist.

## Steps
1. Wechseln Sie in den Bereich Research Ihres Projekts und öffnen Sie die PDF-Bibliothek.
2. Filtern Sie die Dokumentenliste nach dem Status Fehlgeschlagen, um betroffene Dateien zu isolieren.
3. Öffnen Sie ein fehlerhaftes PDF, um das Verarbeitungsprotokoll und die Fehlermeldung einzusehen.
4. Prüfen Sie, ob die Datei einen Passwortschutz aufweist oder fehlerhafte Vektorgrafiken enthält.
5. Vergewissern Sie sich, dass die Datei öffentlich erreichbar ist und sich in Standard-PDF-Betrachtern öffnen lässt.
6. Stellen Sie in KI-Pipeline-Admin sicher, dass die OCR-Rückfallebene für gescannte Dokumente aktiviert ist.

## What happens next?
Werden fehlerhafte Dateien auf dem Webserver durch standardkonforme, unverschlüsselte Dokumente ersetzt, können nachfolgende Pipeline-Läufe den Text sauber parsen und bewerten.

## Important notes
GEOlyse überspringt fehlerhafte PDFs, damit der Gesamtlauf nicht abbricht. Nicht lesbare Dokumente fließen mit dem Status Fehlgeschlagen ein und liefern keine positiven Belege für Kriterien wie Authority oder Citation.
