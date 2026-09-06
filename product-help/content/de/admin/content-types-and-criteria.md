---
id: content-types-and-criteria
version: 1
title: Zuordnung von Inhaltstypen zu Bewertungskriterien
locale: de
visibility: authenticated
contexts:
  - global
  - admin
intents:
  - kriterien inhaltstypen zuordnen
  - inhaltstypen bewertung
  - bewertungskriterien konfigurieren
  - kriterien akademische pdfs
keywords:
  - inhaltstypen
  - kriterien
  - html-seiten
  - akademische pdfs
  - coverage
  - authority
suggested_prompts:
  - "Wie werden Kriterien verschiedenen Inhaltstypen zugeordnet?"
  - "Welche Kriterien gelten für akademische PDFs im Vergleich zu Webseiten?"
actions:
  - open_ai_pipeline_admin
related_articles:
  - ai-pipeline-prompts
  - manual-page-evaluation
  - pdf-processing-failed
last_reviewed: 2026-09-05
---

## Short answer
GEOlyse bewertet HTML-Webseiten und akademische PDF-Dokumente anhand der sechs kanonischen Kriterien: Coverage, Evidence, Coherence, Clarity, Authority und Citation. Dieser Administrationsbereich regelt die formatspezifischen Rubriken und Kriteriengewichtungen.

## Steps
1. Rufen Sie KI-Pipeline-Admin auf und öffnen Sie den Bereich Inhaltstypen & Kriterien.
2. Wählen Sie das gewünschte Dokumentenformat: HTML-Webseiten oder Akademische PDFs.
3. Überprüfen Sie die aktive Kriterienmatrix für den ausgewählten Inhaltstyp.
4. Prüfen Sie die Kriteriengewichtung (z. B. stärkere Betonung von Citation und Authority bei Studienplänen).
5. Passen Sie Schwellenwerte an, die Handlungsempfehlungen für niedrige Teilnoten auslösen.
6. Klicken Sie auf Kriterienzuordnung speichern.

## What happens next?
In Stufe 4 der Pipeline werden Dokumente anhand der formatspezifischen Rubrik analysiert. Die ermittelten Kriterienwerte (0 bis 100) fließen gewichtet in den übergeordneten GEO-Gesamtwert ein.

## Important notes
Webseiten fokussieren Direktheits-Coverage und hierarchische Klarheit, während Forschungs-PDFs vor allem auf institutionelle Autorität und Zitate geprüft werden. Alle Bewertungen stützen sich ausnahmslos auf die sechs kanonischen Kriterien.
