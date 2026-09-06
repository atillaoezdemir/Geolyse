---
id: pdf-evaluation
version: 1
title: Bewertung akademischer PDFs nach GEO-Kriterien
locale: de
visibility: authenticated
contexts:
- projects
- research
intents:
- pdf kriterien bewerten
- akademische pdf benotung
- wie pdfs bewertet werden
- pdf geo auswertung
keywords:
- pdf bewertung
- akademische kriterien
- modulhandbücher
- akkreditierung
- coverage
- evidenz
suggested_prompts:
- Wie bewertet GEOlyse akademische PDF-Dokumente?
- Welche Kriterien werden auf Modulhandbücher und Prüfungsordnungen angewendet?
actions:
- open_research
related_articles:
- pdf-detail
- pdf-ocr
- pdf-content-snapshots
last_reviewed: '2026-09-05'
---

## Short answer

Akademische PDFs werden durch spezialisierte LLM-Prompts anhand der 6 kanonischen Kriterien auf inhaltliche Vollständigkeit, regulatorische Präzision, strukturelle Transparenz und institutionelle Autorität geprüft. Hierbei fließen formale Prüfungsordnungen, Modulhandbücher und Akkreditierungsberichte ein.

## Steps

1. Navigieren Sie im aktiven Projekt zum Bereich Research und öffnen Sie die PDF-Bibliothek.
2. Wählen Sie ein bereits bewertetes Dokument aus der Liste, um dessen vollständigen Auswertungsbericht im PDF-Detail zu laden.
3. Begutachten Sie die Einzelergebnisse für Coverage (Vollständigkeit der Lehrinhalte), Evidenz (konkrete Regelungen) sowie Autorität und Nachweise.
4. Prüfen Sie identifizierte inhaltliche Lücken wie fehlende ECTS-Aufschlüsselungen, unklare Zulassungsvoraussetzungen oder veraltete Datumsangaben.
5. Vergleichen Sie das Einzelergebnis des Dokuments mit dem Durchschnittswert aller auditierten Hochschul-PDFs.

## What happens next?

Die detaillierten Bewertungsergebnisse münden automatisch in konkrete Dokumenten-Empfehlungen. Webteams und Fakultätsredaktionen erhalten damit gezielte Hinweise auf strukturelle Mängel, unvollständige Klauseln oder Lesbarkeitsprobleme, die behoben werden sollten.

## Important notes

- KI-Suchmaschinen greifen bei Detailfragen von Studieninteressierten bevorzugt auf offizielle und zitierfähige PDF-Ordnungen zurück.
- Strukturierte Modulbeschreibungen mit expliziten Leistungspunkten, Prüfungsformen und Lernzielen erzielen überdurchschnittlich hohe Bewertungen.
- Ergebnisse werden anhand des eindeutigen Datei-Hashes zwischengespeichert und nur bei inhaltlichen Dateiänderungen neu berechnet.
