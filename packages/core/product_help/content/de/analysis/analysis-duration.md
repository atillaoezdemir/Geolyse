---
id: analysis-duration
version: 1
title: Einflussfaktoren auf die Analysedauer und Laufzeiten
locale: de
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - Wie lange dauert eine Analyse
  - Dauer der Analyse
  - Warum dauert die Pipeline so lange
  - Analyse beschleunigen
keywords:
  - Dauer
  - Laufzeit
  - OCR-Verarbeitung
  - PDF-Menge
  - Seitenzahl
  - LLM-Ratenbegrenzung
  - Performance
suggested_prompts:
  - "Wie lange dauert ein vollständiges Website-Audit üblicherweise?"
  - "Welche Faktoren beeinflussen die Laufzeit der Pipeline?"
actions:
  - open_history
  - open_project_overview
related_articles:
  - pdf-processing-stage
  - analysis-stages
  - pipeline-status
last_reviewed: 2026-09-05
---

## Short answer

Die Dauer einer Analyse hängt maßgeblich von den definierten Crawl-Limits, der Anzahl gefundener Seiten, dem Umfang gescannter PDFs mit OCR-Bedarf und der LLM-Verarbeitungsgeschwindigkeit ab.

## Steps

1. Öffnen Sie die Analysehistorie, um die Laufzeiten früherer Audits miteinander zu vergleichen.
2. Klicken Sie auf einen bestimmten Lauf, um die benötigte Zeit pro Stufe einzusehen.
3. Identifizieren Sie Phasen mit längerer Dauer, wie die PDF-Verarbeitung oder die LLM-Bewertung.
4. Passen Sie bei Bedarf Projektparameter an, etwa durch Reduzierung des URL-Limits oder Deaktivierung von PDFs.
5. Starten Sie einen Testlauf, um die optimierte Laufzeit unter den neuen Einstellungen zu überprüfen.

## What happens next?

Die fünf Stufen beanspruchen unterschiedliche Verarbeitungszeiten: Discovery schließt je nach Sitemap-Größe meist innerhalb weniger Sekunden bis Minuten ab. Die Inhaltsextraktion richtet sich nach Seitenzahl und Server-Reaktionszeiten (typischerweise 1 bis 5 Minuten). Reine Text-PDFs werden schnell extrahiert; gescannte Dokumente mit OCR verlängern die Phase spürbar. Die LLM-Bewertung versendet Batches an das Sprachmodell; Dauer wird durch Dokumentenzahl und API-Ratenlimits bestimmt. Die Synthese führt Score-Berechnungen in der Datenbank innerhalb weniger Sekunden aus.

## Important notes

- Typische Läufe mittelgroßer Websites dauern zwischen 5 und 15 Minuten; umfangreiche PDF-Archive benötigen länger.
- Sie können das Browserfenster während der Analyse schließen; die Ausführung läuft serverseitig weiter.
- Ein reduziertes Seitenlimit oder der Verzicht auf PDF-OCR beschleunigt Audits erheblich.
- Ein integriertes Drosselungsmanagement schützt vor Überschreitung externer KI-Ratenbegrenzungen.
