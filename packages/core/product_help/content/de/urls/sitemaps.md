---
id: sitemaps
version: 1
title: XML-Sitemaps verarbeiten
locale: de
visibility: authenticated
contexts:
  - urls
  - projects
intents:
  - xml sitemap erkennung
  - wie sitemaps genutzt werden
  - sitemap url konfigurieren
  - sitemap index parsen
keywords:
  - sitemap
  - xml-sitemap
  - sitemap-index
  - kanonische urls
  - discovery-seed
  - crawl-umfang
suggested_prompts:
  - "Wie nutzt GEOlyse XML-Sitemaps zur Seitenerkennung?"
  - "Kann ich eine benutzerdefinierte Sitemap-URL in den Einstellungen hinterlegen?"
actions:
  - open_project_settings
related_articles:
  - robots-txt
  - url-discovery
last_reviewed: 2026-09-05
---

## Short answer

GEOlyse erkennt und verarbeitet XML-Sitemaps aus der robots.txt oder Standardpfaden automatisch, um die Erkennungswarteschlange schnell mit kanonischen URLs zu befüllen.

## Steps

1. Öffnen Sie die **Projekteinstellungen** und wechseln Sie zum Bereich **Crawl-Umfang**.
2. Standardmäßig prüft GEOlyse Standardpfade wie `/sitemap.xml` sowie Verweise in der `robots.txt`.
3. Liegt Ihre Sitemap an einem alternativen Ort, tragen Sie die Adresse in das Feld **Benutzerdefinierte Sitemap-URL** ein.
4. Prüfen Sie die URL auf Erreichbarkeit und Tippfehler, bevor Sie den Vorgang abschließen.
5. Klicken Sie auf **Änderungen speichern**, um die Einstellung zu übernehmen.
6. Starten Sie einen Analyselauf, um das Parsen der Sitemap auszulösen.

## What happens next?

Der Worker lädt die Sitemap oder den Sitemap-Index herunter, prüft alle Einträge auf erlaubte Hostnamen und speist gültige Adressen in die Analyse-Pipeline ein.

## Important notes

- Sitemaps mit tausenden URLs werden durch das im Projekt konfigurierte maximale URL-Limit begrenzt.
- Auch URLs aus Sitemaps durchlaufen Ihre definierten Pfadausschluss- und Einschlussregeln.
- Die Sitemap-Verarbeitung stellt sicher, dass auch tief verschachtelte Seiten ohne prominente Menü-Links auditiert werden.
