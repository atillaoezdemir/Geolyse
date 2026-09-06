---
id: crawl-depth
version: 1
title: Crawl-Tiefe konfigurieren
locale: de
visibility: authenticated
contexts:
  - urls
  - projects
intents:
  - crawl-tiefe verstehen
  - crawl-tiefe einstellen
  - wie tief crawlt das system
  - link-hop ebenen
keywords:
  - crawl-tiefe
  - link-hops
  - tiefenebene
  - hierarchie-traversierung
  - sprungdistanz
  - crawl-umfang
suggested_prompts:
  - "Was bedeutet die Crawl-Tiefe in GEOlyse?"
  - "Wie beeinflusst eine höhere Crawl-Tiefe die Analysedauer?"
actions:
  - open_project_settings
related_articles:
  - crawl-limits
  - url-discovery
last_reviewed: 2026-09-05
---

## Short answer

Die Crawl-Tiefe bestimmt, wie viele Link-Ebenen (Sprünge) ausgehend von der Start-URL der Crawler bei der automatischen Erkennung maximal verfolgen darf.

## Steps

1. Rufen Sie die **Projekteinstellungen** auf und suchen Sie den Bereich **Crawl-Parameter**.
2. Finden Sie das Auswahlfeld **Maximale Crawl-Tiefe**.
3. Wählen Sie die Tiefe: Stufe 0 analysiert nur die Start-URL; Stufe 1 erfasst direkt verlinkte Seiten; Stufe 2 und höher folgt Verlinkungen tiefer in die Struktur.
4. Stimmen Sie die Tiefe mit Ihrem maximalen URL-Limit ab, um unkontrolliertes Seitenwachstum zu vermeiden.
5. Klicken Sie auf **Änderungen speichern**, um die Einstellung dauerhaft zu sichern.

## What happens next?

Bei der Linkerkennung registriert das System die minimale Distanz jeder URL zur Startseite. Links, die das festgelegte Tiefenlimit überschreiten, werden bei der Analyse ignoriert.

## Important notes

- Eine höhere Tiefe führt bei großen Portalen zu einem exponentiellen Anstieg gefundener Links.
- Die Kombination von Tiefenlimits mit Pfad-Präfixen kanalisiert tiefe Crawls gezielt auf Kerninhalte.
- Das Anpassen der Crawl-Tiefe berührt oder löscht zu keinem Zeitpunkt historische Daten oder Scores.
