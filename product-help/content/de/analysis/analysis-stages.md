---
id: analysis-stages
version: 1
title: Die fünf Phasen der Analysepipeline
locale: de
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - Was sind die Analysephasen
  - Schritte der Analysepipeline
  - Die 5 Stufen verstehen
  - Ablauf der Pipeline
keywords:
  - Phasen
  - Discovery
  - Extraktion
  - PDF-Verarbeitung
  - LLM-Bewertung
  - Synthese
  - Pipeline
suggested_prompts:
  - "Welche fünf Stufen durchläuft eine GEOlyse-Analyse?"
  - "Was geschieht in den einzelnen Schritten der Pipeline?"
actions:
  - open_history
  - open_project_overview
related_articles:
  - discovery-stage
  - llm-evaluation-stage
  - synthesis-stage
last_reviewed: 2026-09-05
---

## Short answer

Der GEOlyse-Analyseworkflow gliedert sich in fünf aufeinanderfolgende Stufen: Discovery, Inhaltsextraktion, PDF-Verarbeitung mit OCR, LLM-Bewertung sowie Score- und Empfehlungssynthese.

## Steps

1. Rufen Sie die Analysehistorie des ausgewählten Projekts auf.
2. Klicken Sie auf einen aktiven oder abgeschlossenen Eintrag, um die Detailansicht des Laufs zu öffnen.
3. Prüfen Sie die Phasenübersicht im oberen Bereich der Auswertungsmaske.
4. Begutachten Sie die Status-Badges, Seitenzähler und Zeitstempel der einzelnen Stufen.
5. Verfolgen Sie den automatischen Übergang der Pipeline von Stufe eins bis Stufe fünf.

## What happens next?

Jede Stufe übernimmt eine spezialisierte Aufgabe im Audit-Prozess: Stufe 1 (Discovery) ermittelt Ziel-URLs durch Auslesen von XML-Sitemaps und rekursives Verfolgen interner Verlinkungen. Stufe 2 (Extraktion) ruft HTML-Seiten ab, bereinigt den DOM-Baum von Navigationselementen und speichert bereinigte Text-Snapshots. Stufe 3 (PDF-Verarbeitung) lädt verlinkte PDF-Dokumente herunter, extrahiert Texte und führt bei Scans eine optische Zeichenerkennung (OCR) durch. Stufe 4 (LLM-Bewertung) bewertet extrahierte Inhalte anhand der sechs kanonischen Kriterien (Coverage, Evidence, Coherence, Clarity, Authority, Citation). Stufe 5 (Synthese) führt Einzelbewertungen zusammen, berechnet den Gesamt-GEO-Score und leitet priorisierte Empfehlungen ab.

## Important notes

- Die Phasen werden strikt sequentiell abgearbeitet; ein vorzeitiger Fehler bricht nachgelagerte Stufen kontrolliert ab.
- Ist die PDF-Analyse deaktiviert, wird Stufe drei übersprungen und die Pipeline geht direkt zur LLM-Bewertung über.
- Detailprotokolle und Zählerstände jeder Stufe lassen sich in der Ausführungsansicht der Historie nachvollziehen.
- Ein automatischer Heartbeat überwacht kontinuierlich die Aktivität der Worker während aller Phasen.
