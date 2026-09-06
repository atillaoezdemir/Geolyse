---
id: website-blocks-crawler
version: 1
title: Beheben von Crawler-Blockaden und Firewall-Sperren
locale: de
visibility: authenticated
contexts:
  - project
  - admin
intents:
  - website blockiert crawler
  - http 403 forbidden
  - cloudflare blockade
  - waf blockiert crawl
keywords:
  - crawler blockiert
  - http 403
  - cloudflare
  - waf
  - ratenbegrenzung
  - firewall
suggested_prompts:
  - "Warum meldet die Ziel-Website HTTP 403 an den Crawler?"
  - "Wie löse ich Cloudflare- oder Firewall-Blockaden beim Crawlen?"
actions:
  - open_site_fetch_admin
  - open_ai_pipeline_admin
related_articles:
  - robots-txt
  - fetch-site
  - invalid-ssl
last_reviewed: 2026-09-05
---

## Short answer
Bricht ein Crawl vorzeitig ab und meldet Statuscodes wie HTTP 403 Forbidden oder 429 Too Many Requests, blockiert eine Web Application Firewall (WAF) oder ein Bot-Schutzdienst den Zugriff des GEOlyse-Crawlers.

## Steps
1. Öffnen Sie Site-Fetch-Admin und führen Sie einen isolierten Testabruf auf die fehlerhafte URL aus.
2. Untersuchen Sie den Statuscode und die Server-Header (z. B. cf-ray, server: cloudflare oder akamai).
3. Kontrollieren Sie, ob der Server anstelle von HTML eine Captcha-Prüfseite ausliefert.
4. Öffnen Sie KI-Pipeline-Admin > Grenzwerte und erhöhen Sie die Domain-Verzögerung auf mindestens 1000 ms.
5. Verwalten Sie die Zielseite selbst, tragen Sie den User-Agent und die IP des GEOlyse-Crawlers in die WAF-Freigabeliste ein.
6. Wiederholen Sie den Test in Site-Fetch-Admin, bis der Statuscode HTTP 200 OK bestätigt wird.

## What happens next?
Nach erfolgreicher Freigabe oder Erhöhung der Abrufintervalle kann der Crawler alle Unterseiten ungehindert auslesen, ohne Sicherheitssperren auszulösen.

## Important notes
GEOlyse verhält sich strikt regelkonform. Vermeiden Sie aggressive Crawls ohne Verzögerung. Bei Audits universitärer Produktivsysteme empfiehlt sich stets die vorherige Abstimmung mit den zuständigen Webmastern.
