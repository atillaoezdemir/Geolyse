---
id: clarity
version: 1
title: "Kriterium 4: Verständlichkeit & Formatierung (Clarity)"
locale: de
visibility: authenticated
contexts:
  - scores
  - projects
intents:
  - was ist clarity kriterium
  - clarity score verbessern
  - lesbarkeit und formatierung
  - semantische überschriften struktur
keywords:
  - clarity
  - kanonische kriterien
  - lesbarkeit
  - formatierung
  - überschriften
  - gliederung
suggested_prompts:
  - "Was prüft das Kriterium Clarity in GEOlyse?"
  - "Wie beeinflussen semantische Überschriften den Wert?"
  - "Können fehlerhafte PDFs die Lesbarkeitswertung senken?"
actions:
  - open_geo_score
  - open_recommendations
related_articles:
  - score-criteria
  - coherence
  - pdf-recommendations
last_reviewed: 2026-09-05
---

## Short answer

Clarity bewertet die sprachliche Verständlichkeit, die syntaktische Klarheit und die formale Gliederung Ihrer Inhalte. Belohnt werden saubere HTML-Überschriftenhierarchien, übersichtliche Aufzählungen und strukturierter Text, den KI-Parser fehlerfrei verarbeiten können.

## Steps

1. Wählen Sie Ihr Projekt aus, öffnen Sie den Reiter **GEO-Score** und klicken Sie auf **Clarity**.
2. Ermitteln Sie Seiten mit unübersichtlichen Bleiwüsten, übermäßigem Amtsdeutsch oder fehlenden Zwischenüberschriften.
3. Gliedern Sie Ihre Inhalte mit semantischen Tags (H1, H2, H3) statt reiner optischer Fettformatierungen.
4. Wandeln Sie lange Schachtelsätze und Aufzählungen in prägnante Listen und tabellarische Übersichten um.
5. Stellen Sie sicher, dass verlinkte PDF-Dateien eine echte, markierbare Textebene besitzen und nicht aus reinen Bildscans bestehen.

## What happens next?

Eine hohe Klarheit ermöglicht es automatisierten Parsern, Kernaussagen exakt zu isolieren und zusammenzufassen, ohne den Kontext in komplexen Tabellen oder verschachtelten Layouts zu verlieren.

## Important notes

- Generative Modelle bevorzugen klar strukturierte, leicht scannbare Texte gegenüber verschachteltem Behördendeutsch.
- Eingescannte PDFs ohne OCR-Textebene erhalten minimale Clarity-Werte, da automatisierte Systeme den Inhalt nicht lesen können.
- Prägnante Leit- und Kernsätze zu Beginn jedes Absatzes steigern sowohl die menschliche Lesbarkeit als auch das maschinelle Verständnis.
