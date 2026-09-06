---
id: url-discovery
version: 1
title: Automatische Link- und URL-Erkennung
locale: de
visibility: authenticated
contexts:
  - urls
  - analysis
intents:
  - automatische url erkennung
  - wie link discovery funktioniert
  - interne links extrahieren
  - discovery pipeline phase
keywords:
  - url-erkennung
  - link-extraktion
  - discovery-phase
  - interne links
  - crawler-traversierung
  - seed-urls
suggested_prompts:
  - "Wie findet GEOlyse neue Seiten auf meiner Website?"
  - "Was passiert während der URL-Erkennungsphase einer Analyse?"
actions:
  - open_project_settings
  - open_project_overview
related_articles:
  - crawl-depth
  - sitemaps
last_reviewed: 2026-09-05
---

## Short answer

Die automatische URL-Erkennung kombiniert XML-Sitemaps, manuelle URLs und das rekursive Auslesen interner HTML-Hyperlinks bis zur konfigurierten Crawl-Tiefe.

## Steps

1. Die Discovery-Phase startet mit der Start-URL, Sitemaps und manuell hinterlegten URLs als Seeds.
2. Beim Abrufen der Seed-Seiten werden interne Hyperlinks (`<a href="...">`) im HTML-Quelltext extrahiert und normalisiert.
3. Jeder gefundene Link wird mit erlaubten Hostnamen, der robots.txt und hinterlegten Pfadregeln abgeglichen.
4. Gültige URLs innerhalb des Tiefenlimits werden in die Warteschlange für die Extraktion aufgenommen.
5. Die Erkennung endet geordnet, wenn alle Pfade erfasst sind oder das maximale URL-Limit erreicht ist.

## What happens next?

Erkannte URLs wechseln in die Phasen der Inhaltsextraktion und PDF-Verarbeitung, wo Texte für die Bewertung anhand der sechs kanonischen Kriterien aufbereitet werden.

## Important notes

- Verwaiste Seiten ohne interne Verlinkung und ohne Eintrag in der Sitemap müssen manuell in den Einstellungen ergänzt werden.
- Detaillierte Discovery-Logs können in den Laufdetails zur genauen Fehlersuche eingesehen werden.
- Die Erkennung verändert oder löscht zu keinem Zeitpunkt bestehende Projektdaten oder Berichte.
