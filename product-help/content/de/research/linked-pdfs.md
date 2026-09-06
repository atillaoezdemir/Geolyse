---
id: linked-pdfs
version: 1
title: Verfolgung verlinkter PDF-Dokumente
locale: de
visibility: authenticated
contexts:
- projects
- research
intents:
- verlinkte pdfs finden
- pdf verlinkungen auf seiten verfolgen
- seiten mit pdf links anzeigen
- entdeckte dokumente prüfen
keywords:
- verlinkte pdfs
- dokumentensuche
- ankertext
- quell urls
- studienpläne
- prüfungsordnungen
suggested_prompts:
- Wie erfasst GEOlyse auf Webseiten verlinkte PDFs?
- Wo sehe ich, welche Seiten auf ein akademisches PDF verlinken?
actions:
- open_research
related_articles:
- pdf-library
- pdf-detail
- page-detail
last_reviewed: '2026-09-05'
---

## Short answer

Verlinkte PDFs sind offizielle Dokumente wie Modulhandbücher, Prüfungsordnungen und Studienführer, die über Hyperlinks auf gecrawlten HTML-Seiten entdeckt und ihren Ursprungs-URLs zugeordnet werden.

## Steps

1. Navigieren Sie zu Research und öffnen Sie das Seitendetail einer gecrawlten Seite.
2. Prüfen Sie den Abschnitt Verlinkte Dokumente, um alle dort verlinkten PDF-Dateien zu sehen.
3. Kontrollieren Sie den Ankertext der Verlinkung, die Ziel-URL und den aktuellen Verarbeitungsstatus.
4. Wechseln Sie alternativ in die PDF-Bibliothek und prüfen Sie die Spalte Entdeckt auf.
5. Klicken Sie auf ein Dokument, um dessen eigenständigen Prüfbericht zu öffnen.

## What happens next?

Neu entdeckte PDFs werden in Stage 3 der Pipeline automatisch heruntergeladen, extrahiert und bei Bedarf per OCR analysiert, um in die Gesamtbewertung einzufließen.

## Important notes

- Nur über reguläre HTML-Links erreichbare PDFs werden gecrawlt; dynamische JavaScript-Klicks werden nicht erfasst.
- Präzise Ankertexte unterstützen generative Suchmaschinen bei der semantischen Themeneinordnung.
- Nicht mehr erreichbare PDF-Links (HTTP 404) erzeugen automatisch eine Warnung in den Empfehlungen.
