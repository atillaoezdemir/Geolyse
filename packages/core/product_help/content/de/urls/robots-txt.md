---
id: robots-txt
version: 1
title: robots.txt-Vorgaben beachten
locale: de
visibility: authenticated
contexts:
  - urls
  - projects
intents:
  - robots.txt behandlung
  - wie crawler robots.txt beachtet
  - durch robots.txt blockiert
  - user-agent richtlinie
keywords:
  - robots.txt
  - disallow regeln
  - user-agent
  - crawler-etikette
  - blockierte pfade
  - web-compliance
suggested_prompts:
  - "Beachtet der GEOlyse-Crawler die Vorgaben der robots.txt?"
  - "Warum werden bestimmte Seiten als durch robots.txt blockiert markiert?"
actions:
  - open_project_settings
related_articles:
  - sitemaps
  - blocked-or-private-url
last_reviewed: 2026-09-05
---

## Short answer

GEOlyse hält sich strikt an den robots.txt-Standard, beachtet Disallow-Anweisungen und Crawl-Delays, um Serverrichtlinien zu respektieren und Überlastungen zu vermeiden.

## Steps

1. Zu Beginn jedes Analyselaufs ruft der Discovery-Worker die Datei `https://example.com/robots.txt` des Zielservers ab.
2. Das System interpretiert die Regeln für den GEOlyse-User-Agent sowie für den allgemeinen Wildcard-Agenten (`*`).
3. Pfade, die einer aktiven `Disallow:`-Regel unterliegen, werden markiert und von der Textextraktion ausgeschlossen.
4. Kontrollieren Sie blockierte URLs in den Ausführungsprotokollen unter **Laufdetails** oder in den Einstellungen.
5. Um blockierte Abschnitte freizugeben, passen Sie die robots.txt-Datei auf Ihrem externen Webserver entsprechend an.

## What happens next?

Blockierte Seiten erhalten einen entsprechenden Sperrvermerk und werden beim Herunterladen von HTML, bei der Textextraktion, OCR und beim KI-Scoring übersprungen.

## Important notes

- Administratoren können Disallow-Vorgaben in den GEOlyse-Einstellungen nicht manuell außer Kraft setzen.
- Die Einhaltung der robots.txt garantiert rechtssichere und schonende Crawl-Prozesse auf institutionellen Servern.
- Änderungen an der externen robots.txt-Datei greifen automatisch beim nächsten Durchlauf der Analyse-Pipeline.
