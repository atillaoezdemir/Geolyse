---
id: page-detail
version: 1
title: Detailansicht der Seitenprüfung
locale: de
visibility: authenticated
contexts:
- projects
- research
intents:
- einzelne seite untersuchen
- kriterienbewertung der seite anzeigen
- geparsten html inhalt prüfen
- audit details der seite einsehen
keywords:
- seitendetail
- url prüfung
- kriterienbewertung
- inhalts snapshot
- metadaten
- forensischer audit
suggested_prompts:
- Wie öffne ich die Detailanalyse einer bestimmten Seite?
- Welche Informationen werden im Seitendetail angezeigt?
actions:
- open_research
related_articles:
- page-findings-overview
- page-audit-signals
- page-evidence
last_reviewed: '2026-09-05'
---

## Short answer

Die Detailansicht einer Seite liefert eine tiefe Diagnose für eine einzelne URL inklusive bereinigtem Text-Snapshot, Metadaten, Einzelnoten der 6 kanonischen Kriterien, Lesbarkeitssignalen und verlinkten PDFs.

## Steps

1. Öffnen Sie im Projekt den Bereich Research und wählen Sie Seiten-Befunde.
2. Klicken Sie auf die Zeile der URL, die Sie eingehend prüfen möchten.
3. Prüfen Sie die Kopfzeile mit kanonischer URL, Seitentitel, Wortanzahl und kombiniertem GEO-Score.
4. Wechseln Sie zwischen den Reitern Kriterien-Aufschlüsselung, Audit-Signale, Evidenz und Verlinkte PDFs.
5. Überprüfen Sie den bereinigten Text-Snapshot, um den genauen Untersuchungstext der KI einzusehen.

## What happens next?

Erkannte Textlücken oder unzureichende Zitationsstrukturen können im CMS behoben werden. Ein anschließender Analyse-Lauf aktualisiert alle Kennzahlen und Kriteriennoten dieser Seite.

## Important notes

- Der Snapshot zeigt den bereinigten Haupttext ohne störende Menüleisten, Header oder Cookie-Banner.
- Die Noten für Coverage, Evidenz, Kohärenz, Klarheit, Autorität und Zitation werden hier einzeln aufgeschlüsselt.
- Der Copilot kann gezielte Fragen zu den Befunden der geöffneten Seite beantworten.
