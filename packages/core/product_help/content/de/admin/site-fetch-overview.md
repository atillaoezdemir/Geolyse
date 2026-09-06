---
id: site-fetch-overview
version: 1
title: Übersicht über die Site-Fetch-Diagnosesandbox
locale: de
visibility: authenticated
contexts:
  - global
  - admin
intents:
  - site-fetch-werkzeug
  - url-extraktion testen
  - diagnose-sandbox
  - crawler debuggen
keywords:
  - site-fetch
  - sandbox
  - crawler-test
  - diagnose
  - ad-hoc-abruf
  - header
suggested_prompts:
  - "Was ist die Site-Fetch-Diagnosesandbox?"
  - "Wie teste ich das Auslesen einer URL ohne neues Projekt?"
actions:
  - open_site_fetch_admin
  - open_dashboard
related_articles:
  - fetch-site
  - manual-page-evaluation
  - website-blocks-crawler
last_reviewed: 2026-09-05
---

## Short answer
Die Site-Fetch-Diagnosesandbox ist ein administratives Testwerkzeug für isolierte Ad-hoc-Abrufe beliebiger Webseiten, ohne dafür ein reguläres Projekt anlegen oder einen vollständigen Pipeline-Audit auslösen zu müssen.

## Steps
1. Wählen Sie im linken Hauptmenü den Eintrag Site-Fetch-Admin aus.
2. Machen Sie sich mit der Eingabeleiste und dem darunterliegenden Diagnosebereich für Verbindungsdetails vertraut.
3. Geben Sie eine Ziel-URL ein, um Netzwerk-Erreichbarkeit, SSL-Handshake und Crawler-Berechtigungen direkt zu testen.
4. Analysieren Sie die zurückgelieferten HTTP-Statuscodes, Server-Header und das bereinigte Markdown.
5. Prüfen Sie in der strukturierten Textvorschau, ob der redaktionelle Hauptinhalt sauber von Navigation und Fußzeilen getrennt wurde.

## What happens next?
Die Sandbox sendet eine isolierte HTTP-Anfrage über die Standard-Crawler-Engine von GEOlyse. Sie verarbeitet das HTML-Dokument und visualisiert alle Rohdaten unmittelbar in Ihrer Browser-Sitzung, ohne Änderungen an der Datenbank vorzunehmen.

## Important notes
Ergebnisse aus der Site-Fetch-Sandbox sind rein flüchtig. Es erfolgt keinerlei Speicherung in Projektverläufen, Aufgabenlisten oder Benchmark-Cluster-Scorecards. Das Werkzeug dient primär der Überprüfung von Crawler-Blockaden und Extraktionsregeln vor Beginn regulärer Audits.
