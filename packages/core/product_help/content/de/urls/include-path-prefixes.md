---
id: include-path-prefixes
version: 1
title: Pfad-Präfixe einschließen
locale: de
visibility: authenticated
contexts:
  - urls
  - projects
intents:
  - pfad-präfixe einschließen
  - crawl auf verzeichnis beschränken
  - bestimmten ordner prüfen
  - url-pfad whitelist
keywords:
  - präfix einschließen
  - pfadfilter
  - whitelist pfad
  - verzeichnis-crawl
  - gezieltes audit
  - pfadregeln
suggested_prompts:
  - "Wie beschränke ich die Analyse auf Bereiche wie /studium?"
  - "Kann ich Pfad-Präfixe nutzen, um den Crawler auf Kernbereiche zu fokussieren?"
actions:
  - open_project_settings
related_articles:
  - exclude-path-prefixes
  - url-scope-overview
last_reviewed: 2026-09-05
---

## Short answer

Durch das Einschließen von Pfad-Präfixen beschränken Sie den Crawler auf festgelegte Unterverzeichnisse, was zielgerichtete Audits für akademische oder geschäftliche Kernbereiche ermöglicht.

## Steps

1. Öffnen Sie die **Projekteinstellungen** und scrollen Sie zum Bereich **Crawl-Umfang**.
2. Finden Sie das Eingabefeld **Pfad-Präfixe einschließen**.
3. Tragen Sie den relativen Pfad ein, den Sie analysieren möchten, beispielsweise `/studium` oder `/fakultaet/forschung/`.
4. Geben Sie mehrere Pfade jeweils in einer separaten Zeile ein, um verschiedene relevante Bereiche zu erfassen.
5. Klicken Sie am Ende des Abschnitts auf **Änderungen speichern**, um die Positivliste zu aktivieren.

## What happens next?

Während der Linkerkennung prüft der Crawler jeden gefundenen Link. Entspricht der Pfad keinem der hinterlegten Präfixe, wird die Adresse automatisch verworfen und nicht heruntergeladen.

## Important notes

- Sind keine Präfixe definiert, erfasst GEOlyse automatisch alle erreichbaren Pfade der erlaubten Hostnamen.
- Pfad-Präfixe müssen mit einem führenden Schrägstrich (`/`) beginnen, um mit der URL-Hierarchie korrekt abgeglichen zu werden.
- Das Filtern von Pfaden schränkt nur künftige Durchläufe ein und löscht niemals zuvor analysierte Seiten oder Berichte.
