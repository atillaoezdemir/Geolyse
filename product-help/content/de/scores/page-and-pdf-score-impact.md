---
id: page-and-pdf-score-impact
version: 1
title: Gewichtung und Einfluss von Webseiten und PDFs
locale: de
visibility: authenticated
contexts:
  - scores
  - projects
intents:
  - einfluss von webseiten und pdfs
  - wie wirken sich pdfs auf geo score aus
  - gewichtung von dokumenten im score
  - pdf evaluation einfluss
keywords:
  - pdf einfluss
  - seitengewichtung
  - dokumentenbewertung
  - textblöcke
  - ocr
  - gesamtwertung
suggested_prompts:
  - "Wie stark beeinflussen PDF-Dokumente den GEO-Score?"
  - "Werden HTML-Webseiten stärker gewichtet als PDFs?"
  - "Warum hat ein unlesbares PDF mein Projektergebnis verschlechtert?"
actions:
  - open_geo_score
  - open_recommendations
related_articles:
  - page-recommendations
  - pdf-recommendations
  - understand-geo-score
last_reviewed: 2026-09-05
---

## Short answer

Sowohl HTML-Webseiten als auch verarbeitete PDF-Dokumente fließen direkt in den GEO-Gesamtwert ein. Die jeweilige Gewichtung richtet sich nach inhaltlicher Tiefe, Anzahl der extrahierten Textblöcke und der Relevanz für Nutzeranfragen.

## Steps

1. Öffnen Sie in Ihrem Projekt den Reiter **GEO-Score** und suchen Sie den Bereich **Beitrag nach Dokumenttyp**.
2. Vergleichen Sie die Teilwertkarten für HTML-Webseiten und PDF-Dokumente.
3. Prüfen Sie das Mengenverhältnis zwischen analysierten Webseiten und per OCR verarbeiteten PDF-Dateien.
4. Identifizieren Sie leistungsschwache PDF-Dateien, die keine markierbare Textebene oder unstrukturierte Tabellen enthalten.
5. Optimieren Sie vorrangig stark genutzte Modulhandbücher, Prüfungsordnungen und Studienführer mit hoher inhaltlicher Tragweite.

## What happens next?

Die gemeinsame Optimierung von HTML- und PDF-Ressourcen stellt sicher, dass KI-Suchmaschinen beim Zugriff auf universitäre Richtlinien und Handbücher maschinenlesbare Inhalte vorfinden.

## Important notes

- Im universitären Umfeld enthalten PDFs oft unverzichtbare Fakten (Studienverlaufspläne, Fristen, Gebühren) und besitzen daher hohes Gewicht.
- Ein einziges fehlerhaftes oder nicht per OCR lesbares PDF kann die Werte für Clarity und Evidence im gesamten Projekt spürbar senken.
- PDFs durchlaufen vor der LLM-Evaluation spezialisierte Textextraktions- und OCR-Pipelinestufen.
