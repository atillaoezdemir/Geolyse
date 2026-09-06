---
id: pdf-processing-status
version: 1
title: Verarbeitungsstatus im PDF-Lebenszyklus
locale: de
visibility: authenticated
contexts:
- projects
- research
intents:
- pdf verarbeitungsstatus prüfen
- pdf zustände
- warum pdf auf ocr wartet
- pdf lebenszyklus phasen
keywords:
- verarbeitungsstatus
- pdf lebenszyklus
- entdeckt
- ocr wartend
- bewertet
- fehlgeschlagen
suggested_prompts:
- Was bedeuten die verschiedenen PDF-Verarbeitungsstatus?
- Warum befindet sich ein PDF im OCR-Status?
actions:
- open_research
related_articles:
- pdf-library
- pdf-ocr
- pdf-detail
last_reviewed: '2026-09-05'
---

## Short answer

Die Verarbeitungsstatus dokumentieren den Weg eines PDF-Dokuments durch die Ingestion-Pipeline: Entdeckt, Herunterladen, OCR wartend, OCR läuft, Extrahiert, Bewertet und Fehlgeschlagen.

## Steps

1. Öffnen Sie Research und rufen Sie die PDF-Bibliothek auf.
2. Prüfen Sie die Spalte Status anhand der farbigen Status-Badges jedes Dokuments.
3. Filtern Sie nach OCR wartend oder OCR läuft, um Dokumente in der optischen Texterkennung zu beobachten.
4. Filtern Sie nach Fehlgeschlagen, um nicht abrufbare, passwortgeschützte oder fehlerhafte Dateien zu identifizieren.
5. Fahren Sie mit der Maus über ein Badge, um Zeitstempel und Fehlermeldungen im Tooltip einzusehen.

## What happens next?

Nach Abschluss von OCR und Textaufbereitung geht das Dokument automatisch in den Status Bewertet über, wodurch Noten und Textauszüge im Detail einsehbar werden und in den Gesamtscore einfließen.

## Important notes

- Passwortgeschützte oder beschädigte Dateien werden als Fehlgeschlagen markiert, ohne den Pipeline-Lauf zu stoppen.
- Sehr umfangreiche Dokumente mit über 100 Seiten verweilen naturgemäß etwas länger im Status OCR läuft.
- Nach Beseitigung von Download-Sperren auf dem Server werden betroffene Dateien beim nächsten Lauf erneut geprüft.
