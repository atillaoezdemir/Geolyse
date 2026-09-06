---
id: manual-page-evaluation
version: 1
title: Manuelle Durchführung von KI-Seitenevaluationen
locale: de
visibility: authenticated
contexts:
  - global
  - admin
intents:
  - seite manuell bewerten
  - llm-bewertung testen
  - manuelle kriterienbewertung
  - testbewertung ausführen
keywords:
  - manuelle bewertung
  - llm-test
  - kriterien-scoring
  - extrahierter text
  - prompt-test
suggested_prompts:
  - "Wie kann ich die KI-Bewertung an einer Beispielseite testen?"
  - "Kann ich eine manuelle Kriterienbewertung für eigenen Text ausführen?"
actions:
  - open_site_fetch_admin
  - open_ai_pipeline_admin
related_articles:
  - site-fetch-overview
  - force-ai-evaluation
  - content-types-and-criteria
last_reviewed: 2026-09-05
---

## Short answer
Die manuelle Seitenevaluation ermöglicht es Administratoren, eigene Texte oder abgerufene Seiten direkt an das LLM zu senden, um die Notengebung der sechs kanonischen Kriterien ohne regulären Audit-Lauf zu testen.

## Steps
1. Öffnen Sie Site-Fetch-Admin und rufen Sie eine Seite ab oder wechseln Sie zu Manuelle Evaluation.
2. Fügen Sie im Textfeld den zu prüfenden Markdown-Inhalt ein oder passen Sie ihn an.
3. Wählen Sie die zu prüfenden Kriterien (Coverage, Evidence, Coherence, Clarity, Authority, Citation).
4. Bestimmen Sie den Dokumenttyp: Standard-Webseite oder Akademisches Dokument.
5. Klicken Sie auf Evaluation ausführen, um den Inhalt an das Sprachmodell zu übermitteln.
6. Prüfen Sie die Teilnoten, Begründungstexte und extrahierten Belegzitate.

## What happens next?
Das LLM bewertet den Text synchron anhand der aktuellen Prompt-Vorlagen und liefert Noten, Belege sowie Optimierungsvorschläge direkt in die Ansicht.

## Important notes
Manuelle Evaluationen dienen rein zu Kalibrierungs- und Testzwecken. Die erzeugten Resultate fließen in keine Projekt-Scorecard ein, verändern keine Verlaufsdaten und belasten keine Projektkontingente.
