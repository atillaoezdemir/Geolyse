---
id: remove-url-from-project-scope
version: 1
title: URLs aus dem Projektumfang entfernen
locale: de
visibility: authenticated
contexts:
  - urls
  - projects
intents:
  - url aus scope entfernen
  - url von crawl ausschließen
  - seite bei audit überspringen
  - url bei analyse ignorieren
keywords:
  - url entfernen
  - url ausschließen
  - umfangsfilter
  - seite überspringen
  - crawler-ausschluss
  - scope-verwaltung
suggested_prompts:
  - "Wie schließe ich eine unerwünschte URL von künftigen Crawls aus?"
  - "Wird mein Projekt gelöscht, wenn ich eine URL aus dem Umfang entferne?"
actions:
  - open_project_settings
related_articles:
  - restore-excluded-url
  - exclude-path-prefixes
last_reviewed: 2026-09-05
---

## Short answer

In den Projekteinstellungen können Sie unerwünschte URLs von künftigen Analyseläufen ausschließen, um irrelevante Seiten, Impressumsangaben oder Duplikate gezielt zu überspringen.

## Steps

1. Öffnen Sie das gewünschte Projekt, wählen Sie **Einstellungen** und rufen Sie den **Crawl-Umfang** auf.
2. Finden Sie die Ziel-URL in der Tabelle der erkannten oder manuell eingeschlossenen Adressen.
3. Klicken Sie neben dem Eintrag auf das Symbol bzw. die Schaltfläche **Ausschließen**.
4. Überprüfen Sie in der Liste, dass die URL nun den Status **Ausgeschlossen** erhält.
5. Alternativ tragen Sie die exakte URL in das Eingabefeld für manuelle Ausschlüsse ein und speichern die Ansicht.

## What happens next?

Bei künftigen Durchläufen gleicht der Crawler gefundene Links mit der Ausschlussliste ab und überspringt diese Adressen vollständig, was die Analysedauer verkürzt und wertvolle KI-Tokens spart.

## Important notes

- Das Ausschließen einer URL löscht NIEMALS das Projekt, historische Läufe, bestehende Scores oder sonstige Projektdaten.
- Ausschlüsse wirken sich ausschließlich auf zukünftige Pipeline-Läufe aus und können jederzeit wieder aufgehoben werden.
- Um ganze Ordnerstrukturen auszuschließen, empfiehlt sich die Nutzung von Pfad-Präfix-Ausschlüssen anstelle einzelner URLs.
