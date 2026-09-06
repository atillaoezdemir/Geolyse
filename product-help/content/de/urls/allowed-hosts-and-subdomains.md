---
id: allowed-hosts-and-subdomains
version: 1
title: Erlaubte Hosts und Subdomains
locale: de
visibility: authenticated
contexts:
  - urls
  - projects
intents:
  - erlaubte hosts konfigurieren
  - subdomains im projekt crawlen
  - multi-domain crawl scope
  - externe hostnamen freigeben
keywords:
  - erlaubte hosts
  - subdomains
  - host-whitelist
  - domainübergreifender crawl
  - domain-scope
  - crawl-grenze
suggested_prompts:
  - "Kann GEOlyse auch Subdomains wie forschung.example.de crawlen?"
  - "Wie füge ich zusätzliche erlaubte Hostnamen zu meinem Projekt hinzu?"
actions:
  - open_project_settings
related_articles:
  - url-scope-overview
  - crawl-limits
last_reviewed: 2026-09-05
---

## Short answer

Standardmäßig beschränkt GEOlyse den Crawl auf den Hostnamen der Start-URL. Über Erlaubte Hosts können Sie gezielt Subdomains und verwandte Hostnamen für die Analyse freigeben.

## Steps

1. Rufen Sie die **Projekteinstellungen** auf und navigieren Sie zu **Crawl-Umfang**.
2. Finden Sie das Konfigurationsfeld **Erlaubte Hosts und Subdomains**.
3. Prüfen Sie den primären Hostnamen, der beim Erstellen des Projekts automatisch hinterlegt wurde.
4. Tragen Sie weitere Subdomains (wie `forschung.example.de` oder `bibliothek.example.de`) in die Liste ein.
5. Bestätigen Sie jeden Eintrag und klicken Sie auf **Änderungen speichern**, um die Whitelist zu sichern.

## What happens next?

Bei der Linkerkennung werden Hyperlinks zu diesen Subdomains als interne Projektseiten gewertet und zur Extraktion eingeplant, anstatt als externe Links verworfen zu werden.

## Important notes

- Links zu Domains außerhalb dieser Liste werden vom Crawler niemals verfolgt und als extern eingestuft.
- Bildet eine Subdomain einen völlig eigenständigen Auftritt mit eigener Redaktion, empfiehlt sich ein separates Projekt.
- Das Erweitern der erlaubten Hosts löscht keinerlei bestehende Projektdaten oder frühere Analyseergebnisse.
