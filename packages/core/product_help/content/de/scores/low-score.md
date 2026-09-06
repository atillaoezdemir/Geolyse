---
id: low-score
version: 1
title: Niedrigen GEO-Score analysieren und beheben
locale: de
visibility: authenticated
contexts:
  - scores
  - projects
intents:
  - niedrigen geo score verbessern
  - warum ist mein score niedrig
  - schlechten score beheben
  - ursachen für punkteabzug
keywords:
  - niedriger score
  - verbesserung
  - kanonische kriterien
  - empfehlungen
  - informationslücken
  - fehlende belege
suggested_prompts:
  - "Warum liegt mein GEO-Score unter 50 Punkten?"
  - "Welche Kriterien sollte ich zuerst optimieren?"
  - "Wie priorisiere ich Maßnahmen bei einem niedrigen Score?"
actions:
  - open_recommendations
  - open_geo_score
related_articles:
  - understand-geo-score
  - recommendations-overview
  - recommendation-priority
last_reviewed: 2026-09-05
---

## Short answer

Ein niedriger GEO-Score (unter 50 von 100 Punkten) weist auf erhebliche Schwächen bei den sechs kanonischen Kriterien hin – meist unzureichende Informationsabdeckung, fehlende Zahlenbelege, unlesbare PDF-Dokumente oder fehlende Zitationsdaten.

## Steps

1. Rufen Sie den Reiter **GEO-Score** auf, um festzustellen, welche der sechs Bewertungskriterien die geringsten Punktwerte aufweisen.
2. Untersuchen Sie vorrangig **Coverage** und **Evidence**; hier liegen oft textarme Seiten, fehlende Fristen oder unbelegte Behauptungen vor.
3. Prüfen Sie **Clarity** auf nicht maschinenlesbare Scan-PDFs oder unstrukturierte HTML-Inhalte ohne Überschriften.
4. Wechseln Sie in den Aufgabenbereich (**Empfehlungen**) und aktivieren Sie den Filter **Hohe Priorität**.
5. Setzen Sie die empfohlenen Text- und Strukturanpassungen in Ihrem Redaktionssystem (CMS) um.
6. Starten Sie nach Veröffentlichung der Änderungen eine erneute Analyse über die Projektkopfzeile.

## What happens next?

Die Pipeline bewertet die aktualisierten Webseiten und PDFs erneut nach allen sechs Kriterien, kalkuliert den Punktestand neu und verschiebt erledigte Aufgaben ins Archiv.

## Important notes

- Defizite bei Coverage und Evidence führen zu den stärksten Punktabzügen, da KI-Modelle nach direkten, belegten Antworten suchen.
- Eingebundene Scan-PDFs ohne OCR-Textebene beeinträchtigen die Clarity- und Citation-Werte des gesamten Projekts massiv.
- Punkteänderungen werden erst sichtbar, wenn eine neue Analysepipeline vollständig abgeschlossen wurde.
