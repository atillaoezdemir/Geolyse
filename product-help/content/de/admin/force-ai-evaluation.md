---
id: force-ai-evaluation
version: 1
title: Erzwingen der KI-Evaluation für bestehende Inhalte
locale: de
visibility: authenticated
contexts:
  - global
  - admin
intents:
  - ki-evaluation erzwingen
  - ohne crawl neu bewerten
  - evaluations-cache umgehen
  - kriteriennoten aktualisieren
keywords:
  - evaluation erzwingen
  - cache umgehen
  - neu bewerten
  - llm-evaluation
  - extrahierter inhalt
suggested_prompts:
  - "Wie bewerte ich Inhalte neu, ohne erneut zu crawlen?"
  - "Was bewirkt die Option KI-Evaluation erzwingen?"
actions:
  - open_ai_pipeline_admin
  - open_history
related_articles:
  - ai-pipeline-steps
  - manual-page-evaluation
  - analysis-failed
last_reviewed: 2026-09-05
---

## Short answer
Die Funktion KI-Evaluation erzwingen umgeht zwischengespeicherte Ergebnisse und führt die LLM-Benotung für bereits extrahierte Seiten und PDFs erneut durch, ohne den Web-Crawl oder die PDF-Extraktion zu wiederholen.

## Steps
1. Öffnen Sie KI-Pipeline-Admin oder den Analyse-Verlauf eines konkreten Projekts.
2. Wählen Sie den gewünschten Lauf oder den betreffenden Seitendatensatz aus.
3. Klicken Sie im Aktionsmenü auf KI-Evaluation erzwingen.
4. Wählen Sie, ob alle sechs Kriterien oder nur bestimmte Kriterien neu bewertet werden sollen.
5. Bestätigen Sie den Vorgang, um die Aufträge an die Worker-Warteschlange zu übergeben.

## What happens next?
Das System lädt das gespeicherte Markdown aus der Datenbank, bewertet es mit den aktiven Prompts neu, aktualisiert Kriterienwerte und Empfehlungen und stößt die Synthese zur Neuberechnung des GEO-Scores an.

## Important notes
Das Erzwingen der Evaluation verbraucht LLM-Token. Die Funktion eignet sich ideal nach Anpassung von Prompt-Vorlagen, um deren Auswirkungen auf bestehende Daten zu prüfen, ohne externe Webserver durch erneutes Crawlen zu belasten.
