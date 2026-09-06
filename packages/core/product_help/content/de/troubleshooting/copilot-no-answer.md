---
id: copilot-no-answer
version: 1
title: Beheben von unbeantworteten Copilot-Anfragen
locale: de
visibility: authenticated
contexts:
  - global
  - copilot
intents:
  - copilot antwortet nicht
  - keine verifizierten inhalte
  - copilot kann nicht antworten
  - unbeantwortete frage copilot
keywords:
  - keine antwort
  - rückfall
  - ohne treffer
  - grounding
  - umformulieren
  - hilfeheft
suggested_prompts:
  - "Warum meldet der Copilot, dass er keine verifizierten Inhalte besitzt?"
  - "Wie formuliere ich meine Frage um, damit der Copilot antwortet?"
actions:
  - open_dashboard
related_articles:
  - copilot-wrong-topic
  - ask-a-question
  - sources-and-citations
last_reviewed: 2026-09-05
---

## Short answer
Der Copilot antwortet mit dem Hinweis, dass keine verifizierten Inhalte für dieses Thema vorliegen, wenn eine Frage nicht mit den hinterlegten Hilfeartikeln übereinstimmt oder thematisch außerhalb der Plattform liegt.

## Steps
1. Überprüfen Sie den genauen Wortlaut Ihrer soeben im Chatfenster gestellten Frage.
2. Ersetzen Sie umgangssprachliche Ausdrücke durch offizielle Plattformbegriffe (wie GEO-Score, Coverage, Citation-Signale oder Benchmark-Cluster).
3. Bezog sich die Anfrage auf ein bestimmtes Projekt, stellen Sie sicher, dass der Copilot im Projektmodus und nicht im globalen Modus läuft.
4. Nutzen Sie einen der vorgeschlagenen interaktiven Prompt-Chips in der Leiste, um passende Frageansätze zu finden.
5. Senden Sie Ihre präzisierte Frage erneut über das Eingabefeld ab.

## What happens next?
Durch anerkannte Fachbegriffe erzielt die interne Such-Engine eindeutige Trefferwerte, lädt die verifizierten Dokumente und formuliert eine ausführliche, belegte Antwort mit Quellennachweisen.

## Important notes
Dieses strikte Verhalten ist eine bewusste Sicherheitsmaßnahme gegen KI-Halluzinationen. Der Copilot erfindet niemals Menüpunkte, Formeln oder Analyseverfahren, die im realen System nicht existieren. So bleibt die Beratung stets zuverlässig.
