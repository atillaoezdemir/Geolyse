---
id: start-analysis
version: 1
title: Projektanalyse starten
locale: de
visibility: authenticated
contexts:
  - projects
  - analysis
intents:
  - Analyse starten
  - Projektaudit ausführen
  - Website-Scan anstoßen
  - Evaluierung beginnen
keywords:
  - Analyse starten
  - Lauf anstoßen
  - Prefect Flow
  - Projektübersicht
  - Audit
  - Start
suggested_prompts:
  - "Wie starte ich eine Analyse für mein Projekt?"
  - "Wo kann ich einen neuen Website-Scan anstoßen?"
actions:
  - start_analysis
  - open_history
  - open_project_overview
related_articles:
  - analysis-stages
  - analysis-overview
  - active-run-conflict
last_reviewed: 2026-09-05
---

## Short answer

Sie können eine neue Website-Analyse direkt über die Projektübersicht oder die Analysehistorie anstoßen, indem Sie die primäre Aktionsschaltfläche betätigen.

## Steps

1. Öffnen Sie die Projektliste über die primäre Seitenleiste.
2. Klicken Sie auf das gewünschte Projekt, um dessen Projektübersicht zu öffnen.
3. Vergewissern Sie sich, dass Basis-URL, Sitemap-Pfad und Crawl-Limits korrekt konfiguriert sind.
4. Klicken Sie im oberen Aktionsbereich auf die Schaltfläche Analyse starten.
5. Bestätigen Sie den Auswahldialog, um den Pipelinelauf in die Warteschlange einzureihen.

## What happens next?

GEOlyse prüft zunächst, ob bereits ein aktiver Lauf für dieses Projekt existiert, vergibt eine eindeutige Lauf-ID und setzt den Status auf Queued. Ein Prefect-Worker übernimmt den Auftrag, schaltet den Status auf Running und beginnt mit der Discovery-Phase. In der Analysehistorie können Sie den Fortschritt, verarbeitete Seitenzahlen und Telemetriedaten in Echtzeit einsehen. Nach dem Durchlauf aller fünf Stufen stehen aktualisierte GEO-Scores und priorisierte Empfehlungen auf der Projektübersicht bereit.

## Important notes

- Das Starten einer Analyse erfordert administrative Zugriffsrechte.
- Befindet sich bereits ein Lauf im Zustand Queued oder Running, wird die Neuanforderung zum Schutz vor Datenkonflikten abgewiesen.
- Stellen Sie sicher, dass die Zielwebsite erreichbar ist und den Crawler nicht durch Firewalls oder Sicherheitsfilter blockiert.
- Ein irrtümlich gestarteter Lauf kann über die Abbruchfunktion in der Historie jederzeit sicher gestoppt werden.
