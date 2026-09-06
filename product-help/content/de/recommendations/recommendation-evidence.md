---
id: recommendation-evidence
version: 1
title: Begründungen und Belege von Empfehlungen prüfen
locale: de
visibility: authenticated
contexts:
  - recommendations
  - tasks
  - projects
intents:
  - belege für empfehlungen einsehen
  - warum das wichtig ist erklärung
  - llm begründung prüfen
  - textzitate zu aufgaben finden
keywords:
  - belege
  - begründung
  - textzitate
  - nachweis
  - warum wichtig
  - llm analyse
suggested_prompts:
  - "Warum wurde diese Empfehlung für meine Seite erstellt?"
  - "Wo sehe ich den Textauszug, der die Empfehlung ausgelöst hat?"
  - "Was bedeutet der Abschnitt 'Warum das wichtig ist'?"
actions:
  - open_recommendations
related_articles:
  - evidence
  - page-recommendations
  - pdf-recommendations
last_reviewed: 2026-09-05
---

## Short answer

GEOlyse liefert für jede Empfehlung konkrete Belege in Form von extrahierten Textzitaten, betroffenen Webadressen und einer verständlichen Begründung („Warum das wichtig ist“) bezüglich der Relevanz für KI-Suchmaschinen.

## Steps

1. Rufen Sie den Bereich **Empfehlungen** in Ihrem Projekt auf.
2. Klappen Sie die Karte der Webseite oder des PDF-Dokuments auf, das Sie untersuchen möchten.
3. Lesen Sie den Abschnitt **Warum das wichtig ist**, um die Auswirkungen auf das Ranking in KI-Suchmaschinen zu verstehen.
4. Klicken Sie auf **AI-Lösungsassistent anzeigen**, um den beanstandeten Textabschnitt im Originalwortlaut einzusehen.
5. Beachten Sie die verknüpften Kriterien-Tags (wie Evidence, Coverage oder Clarity), die den methodischen Ursprung der Bewertung aufzeigen.

## What happens next?

Anhand der exakten Textbelege können Redaktionsteams die betreffenden Stellen im CMS direkt ansteuern und gezielt überarbeiten.

## Important notes

- Alle Belege stammen aus Stufe 4 (LLM-Evaluation) auf Basis der beim Crawling gesicherten Textinhalte.
- Bemängelt eine Aufgabe fehlende Angaben (z. B. fehlende Bewerbungsfristen), zeigt der Belegbereich die unbeantwortete Nutzerfrage an.
- Mit der Schaltfläche zum Kopieren können Textauszüge und Lösungsvorschläge direkt an Fachabteilungen weitergegeben werden.
