---
id: page-recommendations
version: 1
title: Seitenspezifische Empfehlungen umsetzen
locale: de
visibility: authenticated
contexts:
  - recommendations
  - tasks
  - projects
intents:
  - seitenspezifische empfehlungen
  - html webseiten optimieren
  - landingpage für geo verbessern
  - einzelne seite anpassen
keywords:
  - seitenspezifisch
  - html seiten
  - überschriften
  - metadaten
  - faq bereiche
  - redaktionelle pflege
suggested_prompts:
  - "Wie setze ich Empfehlungen für eine bestimmte Webseite um?"
  - "Welche HTML-Anpassungen wirken sich am stärksten aus?"
  - "Kann ich eine einzelne Seite nach der Bearbeitung neu bewerten?"
actions:
  - open_recommendations
related_articles:
  - recommendations-overview
  - page-and-pdf-score-impact
  - content-gaps
last_reviewed: 2026-09-05
---

## Short answer

Seitenspezifische Empfehlungen zielen auf konkrete Onpage-Verbesserungen einzelner HTML-Seiten ab – etwa die Einbindung strukturierter FAQ-Abschnitte, korrekte Überschriftenhierarchien (H1–H3) und direkte Antworten auf Kernfragen.

## Steps

1. Steuern Sie im Bereich **Empfehlungen** den URL-Abschnitt der zu optimierenden Webseite an.
2. Prüfen Sie die Liste der offenen Aufgaben, die explizit dieser URL zugeordnet sind.
3. Öffnen Sie den **AI-Lösungsassistenten**, um optimierte HTML-Vorschläge, Absatzergänzungen oder Schema-Snippets abzurufen.
4. Kopieren Sie den Lösungsvorschlag und binden Sie ihn in Ihrem universitären Web-CMS ein.
5. Veröffentlichen Sie die überarbeitete Seite live im Internet.
6. Klicken Sie im URL-Header auf **Seite neu bewerten**, um einen isolierten Crawl- und Bewertungslauf für diese URL auszulösen.

## What happens next?

Ein gezielter Hintergrund-Worker ruft die aktualisierte URL ab, führt die LLM-Evaluation durch und passt die Seitenpunktzahl innerhalb von zwei Minuten an.

## Important notes

- Die gezielte Einzelseiten-Analyse spart Zeit, da kein vollständiger Crawl aller Projektseiten gestartet werden muss.
- Zentrale Studiengangs- und Institutsübersichten sollten vorrangig vor kurzlebigen Nachrichtenmeldungen bearbeitet werden.
- Vergewissern Sie sich, dass die aktualisierte Webseite einen Status 200 liefert und ohne Login-Schranken öffentlich erreichbar ist.
