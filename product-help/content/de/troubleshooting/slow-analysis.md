---
id: slow-analysis
version: 1
title: Untersuchung von langwierigen Pipeline-Analysen
locale: de
visibility: authenticated
contexts:
  - project
  - analysis
intents:
  - langsame analyse
  - audit dauert zu lange
  - pipeline hängt
  - crawl beschleunigen
keywords:
  - langsame analyse
  - leistung
  - ocr-verzögerung
  - crawl-grenzen
  - dauer
  - worker-durchsatz
suggested_prompts:
  - "Warum benötigt meine Projektanalyse so viel Zeit?"
  - "Wie kann ich die Ausführungsdauer bei großen Websites verkürzen?"
actions:
  - open_history
  - open_ai_pipeline_admin
related_articles:
  - analysis-limits
  - analysis-failed
  - pdf-processing-failed
last_reviewed: 2026-09-05
---

## Short answer
Analyseläufe verlängern sich spürbar bei großen Crawltiefen, hunderten verknüpften PDF-Dokumenten mit rechenintensiver optischer Texterkennung (OCR) oder restriktiven Ratenbegrenzungen und Bandbreitenbeschränkungen der externen Hochschulserver.

## Steps
1. Rufen Sie den Analyse-Verlauf im linken Projektmenü auf und klicken Sie auf den aktuell laufenden Audit.
2. Prüfen Sie die detaillierte Stufenanzeige, um die zeitintensivste Phase des Prüfprozesses ausfindig zu machen.
3. Befindet sich der Lauf in Stufe 3 (PDF-Verarbeitung), kontrollieren Sie, ob viele hochauflösende Scans intensive OCR-Prozesse auslösen.
4. Verweilt der Lauf in Stufe 4 (LLM-Evaluation), prüfen Sie eventuelle API-Ratenbegrenzungen oder Drosselungen des Modellanbieters.
5. Reduzieren Sie für künftige Läufe in den Projekteinstellungen die maximale Crawltiefe und das URL-Seitenlimit.
6. Schalten Sie bei Bedarf optionale OCR-Tiefenprüfungen in der Konsole von KI-Pipeline-Admin gezielt ab.

## What happens next?
Angepasste URL-Grenzen und optimierte Worker-Einstellungen greifen sofort beim nächsten Analyselauf und verkürzen die Gesamtlaufzeit großer Universitätsaudits erheblich.

## Important notes
Hochschul-Websites besitzen oft umfangreiche PDF-Archive mit Prüfungsordnungen, Modulhandbüchern und Berichten. Das Eingrenzen des Crawl-Pfades auf thematische Kernbereiche (wie /studium) verhindert das zeitraubende Herunterladen tausender irrelevanter Verwaltungsdokumente.
