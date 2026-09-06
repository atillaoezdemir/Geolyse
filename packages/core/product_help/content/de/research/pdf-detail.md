---
id: pdf-detail
version: 1
title: PDF-Detailansicht und Befunde
locale: de
visibility: authenticated
contexts:
- projects
- research
intents:
- einzelnes pdf untersuchen
- pdf audit details ansehen
- pdf bewertung prüfen
- pdf metadaten einsehen
keywords:
- pdf detail
- dokumentenprüfung
- seitenanzahl
- ocr ergebnis
- kriterienbewertung
- metadaten
suggested_prompts:
- Welche Metriken werden im PDF-Detail angezeigt?
- Wie prüfe ich die Bewertungsergebnisse eines bestimmten PDFs?
actions:
- open_research
related_articles:
- pdf-library
- pdf-evaluation
- pdf-content-snapshots
last_reviewed: '2026-09-05'
---

## Short answer

Die PDF-Detailansicht liefert eine vollständige und tiefgehende Diagnose eines einzelnen Dokuments. Sie präsentiert alle technischen Metadaten, OCR-Konvertierungsergebnisse, extrahierte Textauszüge sowie differenzierte Bewertungen nach den 6 kanonischen GEO-Kriterien.

## Steps

1. Öffnen Sie im Bereich Research Ihres Projekts den Reiter PDF-Bibliothek.
2. Klicken Sie auf den Titel oder Dateinamen des gewünschten Dokuments, um die Detailansicht aufzurufen.
3. Prüfen Sie die Metadaten-Karte mit Angaben zu Seitenzahl, Dateigröße, SHA-Prüfsumme, MIME-Type und Fundort-URL.
4. Begutachten Sie die Kriterienbewertung für Coverage, Evidenz, Kohärenz, Klarheit, Autorität und Zitation im Kriterien-Panel.
5. Wechseln Sie zum Reiter Inhalts-Snapshots, um den bereinigten Volltext auf Vollständigkeit und korrekte Tabellenformate zu kontrollieren.

## What happens next?

Werden unleserliche Scans, fehlende Strukturierungen oder unvollständige Modulbeschreibungen erkannt, erzeugt GEOlyse automatische Handlungsempfehlungen. Diese Aufgaben werden im Bereich Empfehlungen hinterlegt, um die Erstellung barrierefreier und digitaler Original-PDFs anzuleiten.

## Important notes

- PDF-Dokumente mit eingebettetem Text schneiden bei der KI-Evaluation deutlich besser ab als reine Bildscans.
- Über die eindeutige SHA-Prüfsumme werden unveränderte Dateien bei zukünftigen Durchläufen effizient aus dem Zwischenspeicher geladen.
- Der integrierte Copilot kann bei geöffnetem Dokument gezielt auf spezifische Schwachstellen und Zitate eingehen.
