---
id: enable-or-disable-pipeline-step
version: 1
title: Aktivieren oder Deaktivieren von Schritten der Auswertungspipeline
locale: de
visibility: authenticated
contexts:
  - global
  - admin
intents:
  - pipeline-schritt deaktivieren
  - auswertungsstufe umschalten
  - pdf-ocr ausschalten
  - analysephase aktivieren
keywords:
  - pipeline-schritt
  - umschalten
  - schritt deaktivieren
  - schritt aktivieren
  - ocr umschalten
  - modulare stufe
suggested_prompts:
  - "Kann ich OCR oder tiefgehende PDF-Extraktion in der Pipeline deaktivieren?"
  - "Wie schalte ich optionale Auswertungsschritte um?"
actions:
  - open_ai_pipeline_admin
related_articles:
  - ai-pipeline-steps
  - ai-pipeline-overview
  - admin-safety
last_reviewed: 2026-09-05
---

## Short answer
Administratoren können optionale Schritte der Analyse-Pipeline—wie rechenintensive PDF-Texterkennung (OCR) oder ergänzende Keyword-Heuristiken—gezielt ein- oder ausschalten. Auf diese Weise lässt sich ein optimaler Ausgleich zwischen Ausführungsgeschwindigkeit und Analysetiefe erzielen.

## Steps
1. Öffnen Sie die KI-Pipeline-Administration über das linke Hauptmenü und wechseln Sie zum Reiter Stufen.
2. Suchen Sie nach den modularen Pipeline-Schritten, die mit einem interaktiven Schiebeschalter versehen sind.
3. Wählen Sie den gewünschten Teilschritt aus, beispielsweise die PDF-OCR-Rückfallebene oder die Keyword-Dichte-Extraktion.
4. Klicken Sie auf den Schalter, um den Status zwischen Aktiviert und Deaktiviert zu wechseln.
5. Lesen Sie den Hinweisdialog über die Auswirkungen auf Gesamtlaufzeit und Kriteriendurchdringung aufmerksam durch.
6. Bestätigen Sie den Vorgang, um die geänderte Pipeline-Konfiguration dauerhaft im System zu hinterlegen.

## What happens next?
Alle künftigen Pipeline-Läufe überspringen deaktivierte Schritte automatisch. In den detaillierten Ausführungsprotokollen werden diese Stufen mit dem Status Übersprungen markiert, woraufhin die Pipeline unterbrechungsfrei mit der nächsten Stufe fortfährt.

## Important notes
Kritische Kernphasen—Discovery, Extraktion, LLM-Evaluation und Synthese—lassen sich nicht deaktivieren, da sie zur Berechnung des GEO-Scores zwingend erforderlich sind. Bei deaktivierter OCR liefern reine Bild-PDFs keinen extrahierbaren Text und können vom LLM nicht bewertet werden.
