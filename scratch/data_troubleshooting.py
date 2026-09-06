"""Data definitions for the 17 Troubleshooting product help topics in English and German."""
from __future__ import annotations

TROUBLESHOOTING_ARTICLES = [
    # 25. analysis-run-failed
    {
        "category": "troubleshooting",
        "en": {
            "metadata": {
                "id": "analysis-run-failed",
                "version": 1,
                "title": "Diagnosing and Resolving Failed Analysis Runs",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["project", "analysis"],
                "intents": [
                    "analysis failed",
                    "pipeline run error",
                    "fix failed audit",
                    "diagnose analysis error",
                ],
                "keywords": [
                    "analysis failed",
                    "error",
                    "pipeline run",
                    "stage failure",
                    "retry",
                    "prefect",
                ],
                "suggested_prompts": [
                    "Why did my project analysis fail?",
                    "How do I retry a failed analysis run?",
                ],
                "actions": ["open_history", "contact_support"],
                "related_articles": [
                    "active-pipeline-run",
                    "slow-analysis",
                    "contact-support",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
An analysis run fails when an unrecoverable error occurs during one of the five pipeline stages, such as an unreachable root domain, severe network timeouts, or repeated LLM provider rate limits.

## Steps
1. Navigate to your project's Analysis History tab from the sidebar.
2. Locate the run marked with the red Failed status badge and click on it.
3. Inspect the Stage Breakdown card to pinpoint exactly which stage encountered the error (Discovery, Extraction, PDF Processing, LLM Evaluation, or Synthesis).
4. Review the Error Logs console beneath the stage monitor to read the exception stack trace and HTTP response status codes.
5. If the failure was transient (such as a temporary network blip), click the Retry Run button in the top right corner.

## What happens next?
Retrying an analysis queues a fresh pipeline execution in Prefect. Intermediate artifacts from healthy stages may be reused depending on your pipeline cache settings, expediting the run.

## Important notes
Common causes include remote server firewalls blocking crawler IP addresses (returning HTTP 403), unreachable sitemap XML URLs, or corrupt PDF structures. If the failure persists after a retry, verify crawler reachability using Site Fetch Admin or contact support with the unique Pipeline Run UUID.""",
        },
        "de": {
            "metadata": {
                "id": "analysis-run-failed",
                "version": 1,
                "title": "Diagnose und Behebung fehlgeschlagener Analyseläufe",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["project", "analysis"],
                "intents": [
                    "analyse fehlgeschlagen",
                    "pipeline-lauf fehler",
                    "fehlgeschlagenen audit beheben",
                    "analysefehler diagnostizieren",
                ],
                "keywords": [
                    "analyse fehlgeschlagen",
                    "fehler",
                    "pipeline-lauf",
                    "stufenfehler",
                    "wiederholen",
                    "prefect",
                ],
                "suggested_prompts": [
                    "Warum ist meine Projektanalyse fehlgeschlagen?",
                    "Wie starte ich einen fehlgeschlagenen Analyselauf erneut?",
                ],
                "actions": ["open_history", "contact_support"],
                "related_articles": [
                    "active-pipeline-run",
                    "slow-analysis",
                    "contact-support",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Ein Analyselauf schlägt fehl, wenn in einer der fünf Pipeline-Stufen ein nicht behebbarer Fehler auftritt, beispielsweise durch eine unerreichbare Ziel-Domain, wiederholte Timeouts oder LLM-Ratenbegrenzungen.

## Steps
1. Öffnen Sie den Reiter Analyse-Verlauf in Ihrem Projekt über das linke Menü.
2. Wählen Sie den Lauf aus, der mit dem roten Statusabzeichen Fehlgeschlagen markiert ist.
3. Prüfen Sie die Stufenübersicht, um die fehlerhafte Phase zu identifizieren (Discovery, Extraktion, PDF-Verarbeitung, LLM-Evaluation oder Synthese).
4. Lesen Sie im Fehlerprotokoll unterhalb der Stufenanzeige die genauen Fehlerursachen und HTTP-Statuscodes ab.
5. Handelt es sich um ein vorübergehendes Verbindungsproblem, klicken Sie oben rechts auf Lauf wiederholen.

## What happens next?
Das System reiht einen neuen Ausführungsauftrag in die Prefect-Warteschlange ein. Gültige Zwischenergebnisse vorangegangener Schritte können je nach Cache-Einstellung wiederverwendet werden, was die Laufzeit verkürzt.

## Important notes
Häufige Ursachen sind Web-Application-Firewalls (HTTP 403), fehlerhafte XML-Sitemaps oder unlesbare PDF-Binärdateien. Tritt der Fehler wiederholt auf, prüfen Sie die Erreichbarkeit mit Site-Fetch-Admin oder kontaktieren Sie den Support unter Angabe der Pipeline-Run-UUID.""",
        },
    },
    # 26. active-pipeline-run
    {
        "category": "troubleshooting",
        "en": {
            "metadata": {
                "id": "active-pipeline-run",
                "version": 1,
                "title": "Resolving Active Pipeline Run Conflicts",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["project", "analysis"],
                "intents": [
                    "active pipeline run conflict",
                    "cannot start analysis",
                    "run already in progress",
                    "concurrent run error",
                ],
                "keywords": [
                    "active run",
                    "conflict",
                    "queued",
                    "running",
                    "concurrency",
                    "cancel run",
                ],
                "suggested_prompts": [
                    "Why is the Start Analysis button disabled?",
                    "How do I cancel a stuck active pipeline run?",
                ],
                "actions": ["open_history"],
                "related_articles": [
                    "analysis-failed",
                    "slow-analysis",
                    "pending-actions",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
GEOlyse permits only one active pipeline analysis per project at a time. The Start Analysis button remains disabled whenever a run is currently Queued or Running, preventing database race conditions.

## Steps
1. Navigate to the project's Analysis History screen.
2. Check the top of the execution list for an audit tagged with a spinning blue Running or yellow Queued badge.
3. Click on the active run to monitor live task execution across pipeline stages.
4. If the run is progressing normally, wait for stage 5 (Synthesis) to finalize score calculations.
5. If the run has stalled due to worker timeout or infrastructure issues, click the red Cancel Analysis button in the run action bar.
6. Confirm cancellation to release the project concurrency lock.

## What happens next?
Cancelling an active run instructs the Prefect orchestrator to gracefully abort running worker tasks and update the run status to Cancelled, immediately enabling the Start Analysis button.

## Important notes
Never attempt to bypass concurrency locks by duplicating browser tabs. Running concurrent audits on the same root URL risks triggering IP rate limits on target university servers and corrupts incremental score comparisons.""",
        },
        "de": {
            "metadata": {
                "id": "active-pipeline-run",
                "version": 1,
                "title": "Auflösen von Konflikten durch aktive Pipeline-Läufe",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["project", "analysis"],
                "intents": [
                    "aktiver pipeline-lauf konflikt",
                    "analyse kann nicht gestartet werden",
                    "lauf bereits aktiv",
                    "nebenläufigkeitsfehler",
                ],
                "keywords": [
                    "aktiver lauf",
                    "konflikt",
                    "warteschlange",
                    "in bearbeitung",
                    "nebenläufigkeit",
                    "lauf abbrechen",
                ],
                "suggested_prompts": [
                    "Warum ist die Schaltfläche Analyse starten deaktiviert?",
                    "Wie breche ich einen hängengebliebenen Pipeline-Lauf ab?",
                ],
                "actions": ["open_history"],
                "related_articles": [
                    "analysis-failed",
                    "slow-analysis",
                    "pending-actions",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
GEOlyse erlaubt pro Projekt jeweils nur einen aktiven Pipeline-Lauf. Die Schaltfläche Analyse starten ist gesperrt, solange ein Lauf den Status In Warteschlange oder In Bearbeitung aufweist, um Datenkonflikte zu vermeiden.

## Steps
1. Rufen Sie den Reiter Analyse-Verlauf im betroffenen Projekt auf.
2. Kontrollieren Sie den obersten Eintrag der Liste auf ein blaues Statusabzeichen In Bearbeitung oder ein gelbes Warteschlangen-Symbol.
3. Öffnen Sie den aktiven Lauf, um den Fortschritt der fünf Pipeline-Stufen in Echtzeit zu verfolgen.
4. Schreitet die Analyse regulär voran, warten Sie den Abschluss von Stufe 5 (Synthese) ab.
5. Sollte der Lauf durch Worker-Ausfall blockiert sein, klicken Sie auf die rote Schaltfläche Analyse abbrechen.
6. Bestätigen Sie den Abbruchdialog, um die Projektsperre aufzuheben.

## What happens next?
Der Abbruch weist Prefect an, alle laufenden Teilaufgaben kontrolliert zu beenden. Der Status wechselt zu Abgebrochen und die Schaltfläche zum Starten neuer Analysen wird sofort freigegeben.

## Important notes
Versuchen Sie nicht, parallele Analysen über mehrere Browser-Tabs zu erzwingen. Gleichzeitige Audits derselben Domain können zu IP-Sperren auf Zielservern führen und verfälschen historische Bewertungsverläufe.""",
        },
    },
    # 27. empty-analysis-results
    {
        "category": "troubleshooting",
        "en": {
            "metadata": {
                "id": "empty-analysis-results",
                "version": 1,
                "title": "Troubleshooting Unpopulated Project Scores",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["project", "analysis"],
                "intents": [
                    "no results yet",
                    "scores not showing",
                    "empty project dashboard",
                    "missing geo score",
                ],
                "keywords": [
                    "empty state",
                    "no results",
                    "missing score",
                    "initial run",
                    "dashboard",
                    "first audit",
                ],
                "suggested_prompts": [
                    "Why are all my project scorecards showing dashes?",
                    "How do I generate initial results for a new project?",
                ],
                "actions": ["open_history", "open_dashboard"],
                "related_articles": [
                    "analysis-failed",
                    "slow-analysis",
                    "report-not-ready",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
When a new project is created, all scorecards, criteria radar charts, and recommendation lists display empty state placeholders until the first full pipeline analysis completes successfully.

## Steps
1. Open the project overview page and notice the empty state banners showing dashes ("--") for overall GEO scores.
2. Check the project status badge to confirm that the project is marked Active rather than Inactive.
3. Click the Start Analysis button displayed on the overview card or navigate to Analysis History.
4. Verify your crawl parameters, such as allowed domains and maximum URL limits.
5. Launch the analysis run and monitor the progress bar as it moves through Discovery and Evaluation stages.
6. Refresh the page once the run reaches Completed status.

## What happens next?
Upon completion of the Synthesis stage, aggregate GEO scores are computed and written to database tables. Scorecards, criteria breakdowns, page findings, and formal report buttons immediately populate with live data.

## Important notes
If an audit was started but scores remain empty, visit Analysis History to confirm whether the run failed or was cancelled before reaching stage 5. Completed audits are strictly required before analytics dashboards can render.""",
        },
        "de": {
            "metadata": {
                "id": "empty-analysis-results",
                "version": 1,
                "title": "Fehlerbehebung bei noch nicht berechneten Projektbewertungen",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["project", "analysis"],
                "intents": [
                    "noch keine ergebnisse",
                    "noten werden nicht angezeigt",
                    "leeres projekt-dashboard",
                    "fehlender geo-score",
                ],
                "keywords": [
                    "leerer zustand",
                    "keine ergebnisse",
                    "fehlende noten",
                    "erster lauf",
                    "dashboard",
                    "initialer audit",
                ],
                "suggested_prompts": [
                    "Warum zeigen alle Scorecards meines Projekts nur Striche?",
                    "Wie erzeuge ich erste Ergebnisse für ein neu angelegtes Projekt?",
                ],
                "actions": ["open_history", "open_dashboard"],
                "related_articles": [
                    "analysis-failed",
                    "slow-analysis",
                    "report-not-ready",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Nach dem Erstellen eines neuen Projekts zeigen alle Scorecards, Kriteriendiagramme und Aufgabenlisten leere Platzhalter („--“), bis der allererste Pipeline-Analyselauf erfolgreich abgeschlossen ist.

## Steps
1. Öffnen Sie die Projektübersicht und prüfen Sie die Scorecard-Karten auf Platzhalterstriche.
2. Vergewissern Sie sich anhand des Statusabzeichens, dass das Projekt Aktiv und nicht Inaktiv geschaltet ist.
3. Klicken Sie auf die Schaltfläche Analyse starten in der Übersicht oder wechseln Sie zum Analyse-Verlauf.
4. Prüfen Sie die hinterlegten Crawl-Grenzen wie erlaubte Pfade und maximale Seitenzahlen.
5. Starten Sie den Audit und verfolgen Sie die Fortschrittsanzeige durch alle fünf Stufen.
6. Aktualisieren Sie die Ansicht, sobald der Lauf den Status Abgeschlossen erreicht hat.

## What happens next?
Nach erfolgreichem Abschluss der Synthesestufe werden die Gesamtnoten berechnet und persistiert. Alle Übersichtskarten, Kriterienanalysen, Seitenbefunde und Berichtsfunktionen füllen sich sofort mit echten Daten.

## Important notes
Wurde bereits ein Audit gestartet und die Karten bleiben dennoch leer, prüfen Sie im Analyse-Verlauf, ob der Lauf vor Stufe 5 abgebrochen wurde oder fehlschlug. Nur vollständig abgeschlossene Läufe liefern berechnete Scores.""",
        },
    },
    # 28. slow-analysis
    {
        "category": "troubleshooting",
        "en": {
            "metadata": {
                "id": "slow-analysis",
                "version": 1,
                "title": "Investigating Slow-Running Pipeline Analyses",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["project", "analysis"],
                "intents": [
                    "slow analysis",
                    "audit taking too long",
                    "pipeline stuck",
                    "speed up crawl",
                ],
                "keywords": [
                    "slow analysis",
                    "performance",
                    "ocr delay",
                    "crawl limits",
                    "duration",
                    "worker throughput",
                ],
                "suggested_prompts": [
                    "Why is my project analysis taking hours to finish?",
                    "How can I speed up audit execution for large websites?",
                ],
                "actions": ["open_history", "open_ai_pipeline_admin"],
                "related_articles": [
                    "analysis-limits",
                    "analysis-failed",
                    "pdf-processing-failed",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Analysis runs take longer when auditing websites with extensive page depths, hundreds of linked academic PDFs requiring optical character recognition (OCR), or strict remote server rate limits that throttle crawler requests.

## Steps
1. Navigate to Analysis History and click on the running audit.
2. Inspect the Stage Breakdown to identify which stage is consuming the most time.
3. If the run is in stage 3 (PDF Processing), check whether high-resolution scanned PDFs are triggering CPU-heavy OCR fallback flows.
4. If stage 4 (LLM Evaluation) is slow, check whether external LLM API rate limits are queuing requests.
5. For future runs, open Project Settings to lower the Maximum Crawl Depth and URL Limit parameters.
6. If permissible, disable deep OCR in AI Pipeline Admin to accelerate document parsing.

## What happens next?
Adjusting crawl limits in Project Settings or worker concurrency in AI Pipeline Admin takes effect on subsequent runs, dramatically reducing overall pipeline duration.

## Important notes
University websites often contain massive PDF archives of degree program handbooks and research papers. Limiting the crawl scope to specific URL path prefixes (such as /academics) prevents the crawler from indexing thousands of non-essential administrative documents.""",
        },
        "de": {
            "metadata": {
                "id": "slow-analysis",
                "version": 1,
                "title": "Untersuchung von langwierigen Pipeline-Analysen",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["project", "analysis"],
                "intents": [
                    "langsame analyse",
                    "audit dauert zu lange",
                    "pipeline hängt",
                    "crawl beschleunigen",
                ],
                "keywords": [
                    "langsame analyse",
                    "leistung",
                    "ocr-verzögerung",
                    "crawl-grenzen",
                    "dauer",
                    "worker-durchsatz",
                ],
                "suggested_prompts": [
                    "Warum benötigt meine Projektanalyse so viel Zeit?",
                    "Wie kann ich die Ausführungsdauer bei großen Websites verkürzen?",
                ],
                "actions": ["open_history", "open_ai_pipeline_admin"],
                "related_articles": [
                    "analysis-limits",
                    "analysis-failed",
                    "pdf-processing-failed",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Analyseläufe verlängern sich spürbar bei großen Crawltiefen, hunderten verknüpften PDF-Dokumenten mit rechenintensiver optischer Texterkennung (OCR) oder restriktiven Ratenbegrenzungen und Bandbreitenbeschränkungen der externen Hochschulserver.

## Steps
1. Rufen Sie den Analyse-Verlauf im linken Projektmenü auf und klicken Sie auf den aktuell laufenden Audit.
2. Prüfen Sie die detaillierte Stufenanzeige, um die zeitintensivste Phase des Prüfprozesses ausfindig zu machen.
3. Befindet sich der Lauf in Stufe 3 (PDF-Verarbeitung), kontrollieren Sie, ob viele hochauflösende Scans intensive OCR-Prozesse auslösen.
4. Verweilt der Lauf in Stufe 4 (LLM-Evaluation), prüfen Sie eventuelle API-Ratenbegrenzungen oder Drosselungen des Modellanbieters.
5. Reduzieren Sie für künftige Läufe in den Projekteinstellungen die maximale Crawltiefe und das URL-Seitenlimit.
6. Schalten Sie bei Bedarf optionale OCR-Tiefenprüfungen in der Konsole von KI-Pipeline-Admin gezielt ab.

## What happens next?
Angepasste URL-Grenzen und optimierte Worker-Einstellungen greifen sofort beim nächsten Analyselauf und verkürzen die Gesamtlaufzeit großer Universitätsaudits erheblich.

## Important notes
Hochschul-Websites besitzen oft umfangreiche PDF-Archive mit Prüfungsordnungen, Modulhandbüchern und Berichten. Das Eingrenzen des Crawl-Pfades auf thematische Kernbereiche (wie /studium) verhindert das zeitraubende Herunterladen tausender irrelevanter Verwaltungsdokumente.""",
        },
    },
    # 29. website-blocks-crawler
    {
        "category": "troubleshooting",
        "en": {
            "metadata": {
                "id": "website-blocks-crawler",
                "version": 1,
                "title": "Overcoming Crawler Blocking and Firewall Restrictions",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["project", "admin"],
                "intents": [
                    "website blocks crawler",
                    "http 403 forbidden",
                    "cloudflare blocking",
                    "waf blocking crawl",
                ],
                "keywords": [
                    "crawler blocked",
                    "http 403",
                    "cloudflare",
                    "waf",
                    "rate limit",
                    "firewall",
                ],
                "suggested_prompts": [
                    "Why is my target website returning HTTP 403 to the crawler?",
                    "How do I resolve Cloudflare or firewall crawler blocks?",
                ],
                "actions": ["open_site_fetch_admin", "open_ai_pipeline_admin"],
                "related_articles": [
                    "robots-txt",
                    "fetch-site",
                    "invalid-ssl",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
If a crawl terminates prematurely or logs HTTP 403 Forbidden or 429 Too Many Requests errors, the target web server has blocked the GEOlyse crawler via a Web Application Firewall (WAF) or bot protection service.

## Steps
1. Open Site Fetch Admin to perform a single isolated fetch on the failing URL.
2. Examine the response status code and server headers (such as cf-ray, server: cloudflare, or akamai).
3. Check whether the page responds with an interactive JavaScript captcha challenge rather than HTML content.
4. Navigate to AI Pipeline Admin > Limits and increase the Domain Rate Limit delay to 1000ms or higher.
5. If you manage the target website, add the GEOlyse crawler user-agent and host IP address to your WAF allowlist.
6. Re-test the URL in Site Fetch Admin to ensure HTTP 200 OK before launching a full project analysis.

## What happens next?
Once firewall rules or crawler delays are calibrated, the crawler traverses web pages cleanly without triggering automatic bot mitigation filters.

## Important notes
GEOlyse crawls strictly in accordance with polite web standards. Never attempt to overwhelm remote servers by setting zero-delay concurrency. Always coordinate with institution webmasters when auditing sensitive production networks.""",
        },
        "de": {
            "metadata": {
                "id": "website-blocks-crawler",
                "version": 1,
                "title": "Beheben von Crawler-Blockaden und Firewall-Sperren",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["project", "admin"],
                "intents": [
                    "website blockiert crawler",
                    "http 403 forbidden",
                    "cloudflare blockade",
                    "waf blockiert crawl",
                ],
                "keywords": [
                    "crawler blockiert",
                    "http 403",
                    "cloudflare",
                    "waf",
                    "ratenbegrenzung",
                    "firewall",
                ],
                "suggested_prompts": [
                    "Warum meldet die Ziel-Website HTTP 403 an den Crawler?",
                    "Wie löse ich Cloudflare- oder Firewall-Blockaden beim Crawlen?",
                ],
                "actions": ["open_site_fetch_admin", "open_ai_pipeline_admin"],
                "related_articles": [
                    "robots-txt",
                    "fetch-site",
                    "invalid-ssl",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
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
GEOlyse verhält sich strikt regelkonform. Vermeiden Sie aggressive Crawls ohne Verzögerung. Bei Audits universitärer Produktivsysteme empfiehlt sich stets die vorherige Abstimmung mit den zuständigen Webmastern.""",
        },
    },
    # 30. robots-txt-blocking
    {
        "category": "troubleshooting",
        "en": {
            "metadata": {
                "id": "robots-txt-blocking",
                "version": 1,
                "title": "Diagnosing Exclusions Caused by robots.txt",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["project", "urls"],
                "intents": [
                    "robots.txt exclusion",
                    "crawler respecting robots.txt",
                    "missing pages robots.txt",
                    "diagnose crawl exclusion",
                ],
                "keywords": [
                    "robots.txt",
                    "disallow",
                    "exclusions",
                    "crawler rules",
                    "user-agent",
                    "discovery",
                ],
                "suggested_prompts": [
                    "Why are certain sections of my website not being crawled?",
                    "How does GEOlyse interpret robots.txt directives?",
                ],
                "actions": ["open_site_fetch_admin", "open_history"],
                "related_articles": [
                    "website-blocks-crawler",
                    "fetch-site",
                    "analysis-failed",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
GEOlyse strictly adheres to the Robots Exclusion Protocol. If sections of a website are missing from discovered pages, the target site's robots.txt file likely contains Disallow rules blocking crawler access to those directories.

## Steps
1. In your browser, append /robots.txt to your target website domain (for example, https://example.edu/robots.txt).
2. Alternatively, test the domain's robots.txt using Site Fetch Admin.
3. Search the file for User-agent: * or dedicated bot entries that match your crawler profile.
4. Check whether key directories (such as /courses, /programs, or /pdf) are followed by a Disallow: directive.
5. If you own the website, update the robots.txt file on your web server to permit indexing of necessary educational paths.
6. Re-run project analysis once the updated robots.txt is accessible.

## What happens next?
During stage 1 (Discovery), the crawler fetches the updated robots.txt rules, clears previous path restrictions, and discovers all newly permitted URLs.

## Important notes
GEOlyse will never violate robots.txt Disallow directives, as ethical search engines and AI answer engines also respect these boundaries. If a path is disallowed, AI engines like Perplexity and ChatGPT will similarly fail to cite that content.""",
        },
        "de": {
            "metadata": {
                "id": "robots-txt-blocking",
                "version": 1,
                "title": "Diagnose von Ausschlüssen durch robots.txt",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["project", "urls"],
                "intents": [
                    "robots.txt ausschluss",
                    "crawler beachtet robots.txt",
                    "fehlende seiten robots.txt",
                    "crawl-ausschluss diagnostizieren",
                ],
                "keywords": [
                    "robots.txt",
                    "disallow",
                    "ausschlüsse",
                    "crawler-regeln",
                    "user-agent",
                    "discovery",
                ],
                "suggested_prompts": [
                    "Warum werden bestimmte Abschnitte meiner Website nicht gecrawlt?",
                    "Wie interpretiert GEOlyse die Vorgaben in robots.txt?",
                ],
                "actions": ["open_site_fetch_admin", "open_history"],
                "related_articles": [
                    "website-blocks-crawler",
                    "fetch-site",
                    "analysis-failed",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
GEOlyse beachtet das Robots-Exclusion-Protokoll strikt. Fehlen bestimmte Verzeichnisse in den gecrawlten Seiten, enthält die Datei robots.txt der Zielseite sehr wahrscheinlich Disallow-Anweisungen für diese Pfade.

## Steps
1. Hängen Sie im Browser /robots.txt an Ihre Domain an (z. B. https://hochschule.de/robots.txt).
2. Alternativ können Sie die Datei direkt über Site-Fetch-Admin aufrufen und analysieren.
3. Suchen Sie nach Abschnitten für User-agent: * oder spezifische Crawler-Einträge.
4. Prüfen Sie, ob relevante Pfade (wie /studiengaenge oder /downloads) mit einer Disallow-Regel versehen sind.
5. Verwalten Sie die Website selbst, passen Sie die robots.txt an, um das Auslesen gewünschter Bildungsangebote zu gestatten.
6. Starten Sie nach dem Veröffentlichen der geänderten Datei einen neuen Analyselauf.

## What happens next?
In Stufe 1 (Discovery) lädt der Crawler die neuen robots.txt-Regeln, hebt vorherige Pfadsperren auf und nimmt die freigegebenen Adressen sofort in den Crawl-Umfang auf.

## Important notes
GEOlyse umgeht keine Disallow-Vorgaben, da auch moderne KI-Suchmaschinen wie Perplexity oder ChatGPT diese Sperren respektieren. Für Inhalte mit Disallow-Vermerk kann folglich keine KI-Sichtbarkeit erzielt werden.""",
        },
    },
    # 31. invalid-ssl
    {
        "category": "troubleshooting",
        "en": {
            "metadata": {
                "id": "invalid-ssl",
                "version": 1,
                "title": "Resolving TLS and SSL Certificate Validation Errors",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["project", "admin"],
                "intents": [
                    "ssl certificate error",
                    "tls handshake failure",
                    "invalid certificate",
                    "https connection failed",
                ],
                "keywords": [
                    "ssl",
                    "tls",
                    "certificate",
                    "handshake",
                    "https",
                    "security",
                ],
                "suggested_prompts": [
                    "Why is my analysis failing with an SSL certificate error?",
                    "How do I fix TLS handshake issues during crawl discovery?",
                ],
                "actions": ["open_site_fetch_admin", "contact_support"],
                "related_articles": [
                    "website-blocks-crawler",
                    "fetch-site",
                    "contact-support",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Analysis runs fail during discovery if the target website possesses an expired, self-signed, or improperly configured TLS/SSL certificate. GEOlyse requires valid HTTPS certificates to protect data transport integrity.

## Steps
1. Open the project root URL in a modern web browser and inspect the security padlock in the address bar.
2. Note any browser warnings regarding expired validity dates, domain mismatches, or missing intermediate certificates.
3. Open Site Fetch Admin and attempt to fetch the root URL to inspect raw SSL handshake error traces.
4. Verify that the project domain matches the Common Name (CN) or Subject Alternative Names (SAN) on the certificate.
5. Have your server administrator renew or reconfigure the certificate chain using a recognized Certificate Authority (CA).
6. Re-launch the analysis run once the certificate is valid.

## What happens next?
Once the web server presents a trusted certificate chain, the crawler establishes secure TLS connections without negotiation errors and completes content extraction.

## Important notes
Bypassing SSL verification is disabled by default to prevent man-in-the-middle attacks and ensure accurate evaluation of web security signals. Modern search and AI engines penalize websites with invalid or untrusted SSL configurations.""",
        },
        "de": {
            "metadata": {
                "id": "invalid-ssl",
                "version": 1,
                "title": "Beheben von TLS- und SSL-Zertifikatsfehlern",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["project", "admin"],
                "intents": [
                    "ssl-zertifikatsfehler",
                    "tls-handshake fehlgeschlagen",
                    "ungültiges zertifikat",
                    "https verbindung fehlgeschlagen",
                ],
                "keywords": [
                    "ssl",
                    "tls",
                    "zertifikat",
                    "handshake",
                    "https",
                    "sicherheit",
                ],
                "suggested_prompts": [
                    "Warum schlägt meine Analyse mit einem SSL-Zertifikatsfehler fehl?",
                    "Wie behebe ich TLS-Handshake-Probleme beim Crawlen?",
                ],
                "actions": ["open_site_fetch_admin", "contact_support"],
                "related_articles": [
                    "website-blocks-crawler",
                    "fetch-site",
                    "contact-support",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Analyseläufe brechen in der Discovery-Phase ab, wenn die Ziel-Website ein abgelaufenes, selbstsigniertes oder fehlerhaft eingebundenes TLS/SSL-Zertifikat verwendet. GEOlyse setzt gültige HTTPS-Zertifikate voraus.

## Steps
1. Rufen Sie die Stamm-URL der Website in einem Browser auf und prüfen Sie das Schlosssymbol in der Adressleiste.
2. Achten Sie auf Sicherheitswarnungen zu abgelaufenen Fristen, Domain-Abweichungen oder fehlenden Zwischenzertifikaten.
3. Führen Sie einen Testabruf in Site-Fetch-Admin durch, um die genaue Fehlermeldung des Handshakes einzusehen.
4. Prüfen Sie, ob der eingetragene Domainname mit dem Common Name (CN) oder den SAN-Einträgen des Zertifikats übereinstimmt.
5. Lassen Sie das Zertifikat durch Ihren Server-Administrator über eine vertrauenswürdige Zertifizierungsstelle erneuern.
6. Starten Sie die Analyse nach erfolgreicher Zertifikatsaktualisierung neu.

## What happens next?
Sobald der Webserver eine lückenlose Zertifikatskette vorweist, baut der Crawler verschlüsselte Verbindungen fehlerfrei auf und setzt die Extraktion fort.

## Important notes
Das Ignorieren von Zertifikatsfehlern ist standardmäßig deaktiviert, um Datenintegrität zu sichern. Fehlerhafte SSL-Konfigurationen führen auch bei öffentlichen KI-Systemen zu Abwertungen der institutionellen Vertrauenswürdigkeit.""",
        },
    },
    # 32. pdf-processing-failed
    {
        "category": "troubleshooting",
        "en": {
            "metadata": {
                "id": "pdf-processing-failed",
                "version": 1,
                "title": "Handling Unreadable and Corrupted PDF Documents",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["project", "research"],
                "intents": [
                    "pdf processing failed",
                    "unreadable pdf document",
                    "corrupt pdf file",
                    "pdf ocr error",
                ],
                "keywords": [
                    "pdf",
                    "failed",
                    "corrupt",
                    "password-protected",
                    "ocr",
                    "parsing",
                ],
                "suggested_prompts": [
                    "Why are certain PDF documents failing during analysis?",
                    "How do I fix unreadable or password-protected PDFs?",
                ],
                "actions": ["open_research", "open_ai_pipeline_admin"],
                "related_articles": [
                    "slow-analysis",
                    "analysis-failed",
                    "content-types-and-criteria",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Individual PDF documents fail processing during stage 3 if they are encrypted with password protection, contain corrupted binary data, or consist purely of low-resolution scanned pages when OCR is disabled.

## Steps
1. Navigate to the Research section of your project and open the PDF Library.
2. Filter the document list by status Failed to isolate problematic documents.
3. Click on a failed PDF entry to inspect the processing error log.
4. Check whether the file requires a password or contains un-rendered vector drawing streams.
5. Ensure the PDF file is publicly accessible and can be opened in standard desktop viewers without errors.
6. In AI Pipeline Admin, ensure PDF OCR Fallback is enabled so image-only scans can be converted to text.

## What happens next?
When problematic files are replaced with standard, unencrypted PDF versions on the web server, subsequent audit runs parse and evaluate them against academic criteria smoothly.

## Important notes
GEOlyse skips corrupted or password-protected PDFs to ensure the broader pipeline completes successfully. A failed PDF receives an evaluation status of Skipped/Failed and does not contribute positive signals to Authority or Evidence criteria scores.""",
        },
        "de": {
            "metadata": {
                "id": "pdf-processing-failed",
                "version": 1,
                "title": "Umgang mit unlesbaren und fehlerhaften PDF-Dokumenten",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["project", "research"],
                "intents": [
                    "pdf verarbeitung fehlgeschlagen",
                    "unlesbares pdf dokument",
                    "beschädigte pdf datei",
                    "pdf ocr fehler",
                ],
                "keywords": [
                    "pdf",
                    "fehlgeschlagen",
                    "beschädigt",
                    "passwortgeschützt",
                    "ocr",
                    "parsing",
                ],
                "suggested_prompts": [
                    "Warum schlägt die Verarbeitung bestimmter PDF-Dokumente fehl?",
                    "Wie behebe ich Probleme mit unlesbaren oder passwortgeschützten PDFs?",
                ],
                "actions": ["open_research", "open_ai_pipeline_admin"],
                "related_articles": [
                    "slow-analysis",
                    "analysis-failed",
                    "content-types-and-criteria",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Einzelne PDF-Dokumente schlagen in Stufe 3 fehl, wenn sie passwortgeschützt sind, beschädigte Binärstrukturen aufweisen oder aus reinen Bildscans bestehen, während die optische Zeichenerkennung (OCR) deaktiviert ist.

## Steps
1. Wechseln Sie in den Bereich Research Ihres Projekts und öffnen Sie die PDF-Bibliothek.
2. Filtern Sie die Dokumentenliste nach dem Status Fehlgeschlagen, um betroffene Dateien zu isolieren.
3. Öffnen Sie ein fehlerhaftes PDF, um das Verarbeitungsprotokoll und die Fehlermeldung einzusehen.
4. Prüfen Sie, ob die Datei einen Passwortschutz aufweist oder fehlerhafte Vektorgrafiken enthält.
5. Vergewissern Sie sich, dass die Datei öffentlich erreichbar ist und sich in Standard-PDF-Betrachtern öffnen lässt.
6. Stellen Sie in KI-Pipeline-Admin sicher, dass die OCR-Rückfallebene für gescannte Dokumente aktiviert ist.

## What happens next?
Werden fehlerhafte Dateien auf dem Webserver durch standardkonforme, unverschlüsselte Dokumente ersetzt, können nachfolgende Pipeline-Läufe den Text sauber parsen und bewerten.

## Important notes
GEOlyse überspringt fehlerhafte PDFs, damit der Gesamtlauf nicht abbricht. Nicht lesbare Dokumente fließen mit dem Status Fehlgeschlagen ein und liefern keine positiven Belege für Kriterien wie Authority oder Citation.""",
        },
    },
    # 33. report-not-ready
    {
        "category": "troubleshooting",
        "en": {
            "metadata": {
                "id": "report-not-ready",
                "version": 1,
                "title": "Resolving Disabled Formal Report Generation",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["project", "reports"],
                "intents": [
                    "formal report button disabled",
                    "report not ready",
                    "cannot generate report",
                    "formal report prerequisites",
                ],
                "keywords": [
                    "formal report",
                    "disabled",
                    "not ready",
                    "prerequisites",
                    "audit required",
                    "synthesis",
                ],
                "suggested_prompts": [
                    "Why is the Generate Formal Report button disabled?",
                    "What prerequisites are needed before creating a report?",
                ],
                "actions": ["open_reports", "open_history"],
                "related_articles": [
                    "no-results-yet",
                    "analysis-failed",
                    "benchmark-not-loading",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
The Generate Formal Report button remains disabled until the project has completed at least one full pipeline analysis with successful score synthesis. Reports cannot be compiled from incomplete audits.

## Steps
1. Navigate to the Reports hub from your project sidebar menu.
2. Hover your mouse over the disabled Generate Formal Report button to read the requirement tooltip.
3. Switch to Analysis History to check whether a completed audit exists.
4. If no audit exists or the latest run failed, click Start Analysis to trigger a complete pipeline execution.
5. Wait for stage 5 (Synthesis) to complete and verify that an overall GEO score appears on your project dashboard.
6. Return to Reports; the Generate Formal Report button will now be active and clickable.

## What happens next?
Clicking the enabled report button opens the report configuration modal, allowing you to select language (English or German) and author notes before rendering the formal publication PDF.

## Important notes
Formal reports represent official audit deliverables intended for academic leadership. They require verified criteria calculations and factual citations across all six canonical criteria; draft or partial runs cannot be exported.""",
        },
        "de": {
            "metadata": {
                "id": "report-not-ready",
                "version": 1,
                "title": "Beheben von blockierten formalen Berichtserstellungen",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["project", "reports"],
                "intents": [
                    "formaler bericht button deaktiviert",
                    "bericht nicht bereit",
                    "bericht kann nicht erstellt werden",
                    "voraussetzungen formaler bericht",
                ],
                "keywords": [
                    "formaler bericht",
                    "deaktiviert",
                    "nicht bereit",
                    "voraussetzungen",
                    "audit erforderlich",
                    "synthese",
                ],
                "suggested_prompts": [
                    "Warum ist die Schaltfläche Formalen Bericht erstellen deaktiviert?",
                    "Welche Voraussetzungen müssen vor der Berichtserstellung erfüllt sein?",
                ],
                "actions": ["open_reports", "open_history"],
                "related_articles": [
                    "no-results-yet",
                    "analysis-failed",
                    "benchmark-not-loading",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Die Schaltfläche Formalen Bericht erstellen bleibt deaktiviert, solange für das Projekt kein erfolgreich abgeschlossener Analyselauf mitsamt Synthese vorliegt. Berichte setzen berechnete Scores voraus.

## Steps
1. Öffnen Sie den Bereich Berichte über das linke Projektmenü.
2. Bewegen Sie den Mauszeiger über die ausgegraute Schaltfläche, um den Hinweis-Tooltip zu lesen.
3. Wechseln Sie zum Analyse-Verlauf und überprüfen Sie, ob ein Lauf mit dem Status Abgeschlossen existiert.
4. Liegt noch kein erfolgreicher Lauf vor, klicken Sie auf Analyse starten, um die Pipeline auszuführen.
5. Warten Sie den Abschluss der Synthesephase ab und prüfen Sie das Vorhandensein des GEO-Gesamtwerts.
6. Kehren Sie zu Berichte zurück; der Button ist nun aktiv und farbig hervorgehoben.

## What happens next?
Ein Klick auf den aktiven Button öffnet den Konfigurationsdialog, in dem Sie die Berichtssprache (Deutsch oder Englisch) und optionale Anmerkungen festlegen, bevor das druckfertige PDF erzeugt wird.

## Important notes
Formale Berichte dienen als offizielle Präsentationsdokumente für Hochschulleitungen. Sie erfordern verifizierte Bewertungen aller sechs kanonischen Kriterien; unvollständige Teilläufe können nicht exportiert werden.""",
        },
    },
    # 34. benchmark-not-loading
    {
        "category": "troubleshooting",
        "en": {
            "metadata": {
                "id": "benchmark-not-loading",
                "version": 1,
                "title": "Troubleshooting Benchmark Clusters That Fail to Load",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["global", "benchmarks"],
                "intents": [
                    "benchmark not loading",
                    "benchmark cluster error",
                    "missing benchmark data",
                    "benchmark comparison blank",
                ],
                "keywords": [
                    "benchmark",
                    "cluster",
                    "loading error",
                    "comparison",
                    "deleted member",
                    "empty cluster",
                ],
                "suggested_prompts": [
                    "Why is my benchmark cluster page blank or failing to load?",
                    "How do I fix comparison errors in benchmark clusters?",
                ],
                "actions": ["open_benchmarks", "contact_support"],
                "related_articles": [
                    "project-not-visible",
                    "report-not-ready",
                    "contact-support",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Benchmark clusters fail to load when member projects have no completed audits, when network requests time out, or when cluster configuration references deleted project records.

## Steps
1. Navigate to the Benchmarks overview screen from the main sidebar.
2. Check the cluster card to confirm how many member projects belong to the group.
3. Click on the cluster; if a spinner persists or an error banner appears, check the browser console for network failures.
4. Click Edit Cluster to inspect the member list.
5. Verify that each member project is active and possesses at least one completed analysis run.
6. Remove any broken or un-audited projects, then click Save Cluster.
7. Refresh the benchmark analytics screen.

## What happens next?
The benchmark engine recalculates comparative rankings, criteria matrices, and curriculum matches across valid members, restoring the comparison dashboard.

## Important notes
Deleting a benchmark cluster never deletes member projects. Clusters function as non-destructive comparative groupings. Ensure all member projects have completed audits so cross-institution peer comparisons can calculate accurately.""",
        },
        "de": {
            "metadata": {
                "id": "benchmark-not-loading",
                "version": 1,
                "title": "Fehlerbehebung bei nicht ladenden Benchmark-Clustern",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["global", "benchmarks"],
                "intents": [
                    "benchmark lädt nicht",
                    "benchmark-cluster fehler",
                    "fehlende benchmark-daten",
                    "vergleichsansicht leer",
                ],
                "keywords": [
                    "benchmark",
                    "cluster",
                    "ladefehler",
                    "vergleich",
                    "gelöschtes mitglied",
                    "leeres cluster",
                ],
                "suggested_prompts": [
                    "Warum bleibt meine Benchmark-Cluster-Seite weiß oder lädt nicht?",
                    "Wie behebe ich Darstellungsfehler in Benchmark-Vergleichen?",
                ],
                "actions": ["open_benchmarks", "contact_support"],
                "related_articles": [
                    "project-not-visible",
                    "report-not-ready",
                    "contact-support",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Benchmark-Cluster laden nicht korrekt, wenn enthaltene Mitgliedsprojekte noch keine abgeschlossenen Analysen aufweisen, Anfragen ablaufen oder Verweise auf gelöschte Projekte existieren.

## Steps
1. Öffnen Sie die Übersicht Benchmarks im linken Hauptmenü.
2. Prüfen Sie auf der Cluster-Karte, wie viele Mitgliedsprojekte der Gruppe aktuell zugeordnet sind.
3. Öffnen Sie das Cluster; bleibt der Ladekreis dauerhaft sichtbar, prüfen Sie die Browser-Entwicklerkonsole.
4. Klicken Sie auf Cluster bearbeiten, um die Liste der Mitglieder einzusehen.
5. Stellen Sie sicher, dass alle Mitgliedsprojekte aktiv sind und mindestens einen fertigen Analyselauf besitzen.
6. Entfernen Sie fehlerhafte oder noch nicht analysierte Projekte und speichern Sie das Cluster ab.
7. Laden Sie die Benchmark-Ansicht neu.

## What happens next?
Die Benchmark-Engine berechnet die Vergleichs-Rankings, Kriterienmatrizen und Studiengangsabgleiche für alle gültigen Mitglieder neu und stellt die Diagramme wieder dar.

## Important notes
Das Löschen eines Benchmark-Clusters löscht niemals die darin enthaltenen Mitgliedsprojekte. Cluster stellen rein organisatorische Gruppierungen dar. Für aussagekräftige Peer-Rankings müssen alle Mitglieder analysiert sein.""",
        },
    },
    # 35. project-not-visible
    {
        "category": "troubleshooting",
        "en": {
            "metadata": {
                "id": "project-not-visible",
                "version": 1,
                "title": "Locating Missing Projects Hidden by Filters",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["global", "projects"],
                "intents": [
                    "project not visible",
                    "cannot find project",
                    "missing project in list",
                    "hidden project filter",
                ],
                "keywords": [
                    "missing project",
                    "filter",
                    "archived",
                    "inactive",
                    "search",
                    "visibility",
                ],
                "suggested_prompts": [
                    "Why is my project not showing in the Projects catalog?",
                    "How do I find archived or inactive projects?",
                ],
                "actions": ["open_projects"],
                "related_articles": [
                    "benchmark-not-loading",
                    "permission-problem",
                    "login-problem",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Projects disappear from the primary catalog view when status filters (such as Active, Inactive, or Archived) exclude them, or when an active text search query does not match the project name or domain.

## Steps
1. Navigate to the Projects catalog from the main sidebar.
2. Examine the status filter chips located above the project list (All, Active, Inactive, Archived).
3. If the filter is set to Active, click on All or Archived to reveal projects that were previously archived or deactivated.
4. Clear any text entered in the search bar to ensure results are not constrained by keyword matching.
5. If the project was archived, open its settings and change the status back to Active to restore it to the main view.

## What happens next?
Selecting the All filter chip resets catalog constraints and renders the complete database inventory of your projects, including their current lifecycle status badges.

## Important notes
In GEOlyse, projects are only permanently removed if an administrator explicitly clicked Delete Project in settings. If you cannot find a project after clearing all filters and search queries, verify you are logged into the correct administrative deployment.""",
        },
        "de": {
            "metadata": {
                "id": "project-not-visible",
                "version": 1,
                "title": "Auffinden von Projekten, die durch Filter ausgeblendet sind",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["global", "projects"],
                "intents": [
                    "projekt nicht sichtbar",
                    "projekt nicht gefunden",
                    "fehlendes projekt in liste",
                    "ausgeblendeter projektfilter",
                ],
                "keywords": [
                    "fehlendes projekt",
                    "filter",
                    "archiviert",
                    "inaktiv",
                    "suche",
                    "sichtbarkeit",
                ],
                "suggested_prompts": [
                    "Warum erscheint mein Projekt nicht in der Projektliste?",
                    "Wie finde ich archivierte oder inaktive Projekte wieder?",
                ],
                "actions": ["open_projects"],
                "related_articles": [
                    "benchmark-not-loading",
                    "permission-problem",
                    "login-problem",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Projekte verschwinden meist aus der primären Übersicht, wenn aktive Statusfilter (Aktiv, Inaktiv, Archiviert) greifen oder ein eingegebener Suchbegriff den Projektnamen beziehungsweise die hinterlegte Domain ausschließt.

## Steps
1. Öffnen Sie die Projektliste über das linke Hauptmenü Ihres Arbeitsbereichs.
2. Betrachten Sie die interaktiven Statusfilter-Schaltflächen oberhalb der Tabelle (Alle, Aktiv, Inaktiv, Archiviert).
3. Steht der Filter auf Aktiv, klicken Sie auf Alle oder Archiviert, um stillgelegte Webseiten wieder einzublenden.
4. Löschen Sie eventuell vorhandenen Text vollständig aus dem Suchfeld, um Volltextfilterungen aufzuheben.
5. Möchten Sie ein archiviertes Projekt dauerhaft reaktivieren, öffnen Sie dessen Einstellungen und setzen Sie den Status wieder auf Aktiv.

## What happens next?
Durch Auswahl des Filters Alle hebt die Benutzeroberfläche alle Einschränkungen auf und zeigt den vollständigen Projektbestand Ihrer Installation mitsamt aktuellem Lebenszyklusstatus und Notenwerten an.

## Important notes
Projekte werden in GEOlyse nur dann dauerhaft entfernt, wenn ein Administrator sie ausdrücklich über die Schaltfläche Projekt löschen entfernt hat. Finden Sie ein Projekt trotz Filteraufhebung nicht, prüfen Sie, ob Sie mit der korrekten Serverinstanz verbunden sind.""",
        },
    },
    # 36. login-problem
    {
        "category": "troubleshooting",
        "en": {
            "metadata": {
                "id": "login-problem",
                "version": 1,
                "title": "Troubleshooting Administrator Login and Credential Issues",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["global", "account"],
                "intents": [
                    "cannot login",
                    "login failed",
                    "invalid credentials error",
                    "recover admin password",
                ],
                "keywords": [
                    "login",
                    "credentials",
                    "password",
                    "admin user",
                    "auth",
                    "reset password",
                ],
                "suggested_prompts": [
                    "Why am I getting an Invalid Credentials error on login?",
                    "How can I reset the administrator password in GEOlyse?",
                ],
                "actions": ["open_account"],
                "related_articles": [
                    "session-expired",
                    "permission-problem",
                    "admin-safety",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Login failures occur when an incorrect administrator email or password is submitted, when Caps Lock is enabled, or when backend authentication services cannot reach the platform database.

## Steps
1. On the login screen, carefully re-enter the primary administrator email and password.
2. Check your keyboard to verify that Caps Lock is disabled.
3. Ensure that your browser is not automatically filling outdated credentials from a password autofill extension.
4. If you have forgotten the password, access the server terminal and run the administrative CLI reset script (python create_admin.py) to establish a new password.
5. Return to the login portal, enter the new credentials, and sign in.

## What happens next?
Upon valid credential validation, the authentication service issues an HTTP-only JWT session cookie and redirects you directly to your authenticated platform dashboard.

## Important notes
GEOlyse uses a single-admin authentication model with no public self-service password reset emails. Password resets must be performed through secure command-line tools on the host server to ensure airtight institutional security.""",
        },
        "de": {
            "metadata": {
                "id": "login-problem",
                "version": 1,
                "title": "Fehlerbehebung bei der Administrator-Anmeldung und Zugangsdaten",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["global", "account"],
                "intents": [
                    "anmeldung fehlgeschlagen",
                    "kann mich nicht einloggen",
                    "ungültige anmeldedaten",
                    "admin-passwort wiederherstellen",
                ],
                "keywords": [
                    "login",
                    "anmeldedaten",
                    "passwort",
                    "admin-benutzer",
                    "authentifizierung",
                    "passwort zurücksetzen",
                ],
                "suggested_prompts": [
                    "Warum erhalte ich beim Anmelden die Meldung Ungültige Anmeldedaten?",
                    "Wie setze ich das Administratorpasswort in GEOlyse zurück?",
                ],
                "actions": ["open_account"],
                "related_articles": [
                    "session-expired",
                    "permission-problem",
                    "admin-safety",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Anmeldefehler entstehen meist durch Tippfehler bei E-Mail-Adresse oder Passwort, versehentlich aktivierte Feststelltasten oder temporäre Verbindungsprobleme zwischen Authentifizierungsdienst und Plattformdatenbank.

## Steps
1. Geben Sie die hinterlegte Administrator-E-Mail-Adresse und das Passwort auf der Anmeldeseite sorgfältig erneut ein.
2. Kontrollieren Sie Ihre Computertastatur auf eine versehentlich aktivierte Feststelltaste (Caps Lock).
3. Deaktivieren Sie eventuelle Browser-Erweiterungen oder Passwort-Manager, die veraltete Anmeldedaten automatisch eintragen könnten.
4. Haben Sie das Administrator-Passwort vergessen, nutzen Sie auf dem Host-Server das administrative CLI-Skript (python create_admin.py), um ein neues Kennwort zu vergeben.
5. Rufen Sie die Anmeldemaske erneut auf und melden Sie sich mit den frisch vergebenen Zugangsdaten an.

## What happens next?
Nach erfolgreicher Prüfung der Anmeldedaten stellt der Server ein kryptografisch gesichertes JWT-Sitzungstoken aus und leitet Sie unmittelbar auf Ihr persönliches Arbeits-Dashboard weiter.

## Important notes
GEOlyse arbeitet mit einem strikten Single-Admin-Modell ohne öffentlichen E-Mail-Rücksetzdienst. Die Vergabe neuer Passwörter erfolgt aus Sicherheitsgründen stets über die geschützte Befehlszeile der Serverumgebung, um unberechtigte Zugriffe zuverlässig zu unterbinden.""",
        },
    },
    # 37. session-timeout
    {
        "category": "troubleshooting",
        "en": {
            "metadata": {
                "id": "session-timeout",
                "version": 1,
                "title": "Handling Expired Sessions and Re-Authentication",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["global", "account"],
                "intents": [
                    "session expired",
                    "http 401 unauthorized",
                    "logged out automatically",
                    "re-authenticate session",
                ],
                "keywords": [
                    "session",
                    "token",
                    "jwt",
                    "expired",
                    "timeout",
                    "unauthorized",
                ],
                "suggested_prompts": [
                    "Why was I suddenly redirected to the login screen?",
                    "How do I restore my session after a timeout?",
                ],
                "actions": ["open_account"],
                "related_articles": [
                    "login-problem",
                    "permission-problem",
                    "admin-safety",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
User sessions expire automatically after a prolonged period of inactivity or when authentication tokens reach their configured maximum lifetime, returning HTTP 401 Unauthorized errors on API calls.

## Steps
1. If you encounter a Session Expired banner or are redirected to the sign-in page, review your current work.
2. Enter your administrator credentials on the login screen.
3. Click Sign In to establish a fresh authentication session.
4. Once authenticated, the application automatically returns you to the screen you were previously viewing.
5. If the session continues expiring unusually fast, verify your device's system clock synchronization.

## What happens next?
The backend issues a new cryptographically signed JWT token, restoring full administrative privileges and resuming live WebSocket connections for Copilot and pipeline monitors.

## Important notes
Automated session expiration is an essential security measure safeguarding administrative audit tools against unattended browser hijacking. In-progress pipeline runs and background tasks on the server continue running uninterrupted even when your client session expires.""",
        },
        "de": {
            "metadata": {
                "id": "session-timeout",
                "version": 1,
                "title": "Umgang mit abgelaufenen Sitzungen und Re-Authentifizierung",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["global", "account"],
                "intents": [
                    "sitzung abgelaufen",
                    "http 401 unautorisiert",
                    "automatisch abgemeldet",
                    "sitzung erneut anmelden",
                ],
                "keywords": [
                    "sitzung",
                    "token",
                    "jwt",
                    "abgelaufen",
                    "timeout",
                    "unautorisiert",
                ],
                "suggested_prompts": [
                    "Warum wurde ich unerwartet auf die Anmeldeseite weitergeleitet?",
                    "Wie stelle ich meine Sitzung nach einem Timeout wieder her?",
                ],
                "actions": ["open_account"],
                "related_articles": [
                    "login-problem",
                    "permission-problem",
                    "admin-safety",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Benutzersitzungen laufen nach längerer Inaktivität oder nach Erreichen der konfigurierten Token-Lebensdauer automatisch ab. Nachfolgende API-Anfragen melden daraufhin den Autorisierungsfehler HTTP 401 Unauthorized.

## Steps
1. Erscheint die Benachrichtigung Sitzung abgelaufen oder werden Sie automatisch zur Anmeldeseite geleitet, bewahren Sie Ruhe.
2. Tragen Sie Ihre bekannten Administrator-Zugangsdaten in das Anmeldeformular ein.
3. Klicken Sie auf Anmelden, um eine neue, sichere Sitzung zu eröffnen.
4. Nach erfolgreicher Authentifizierung führt das System Sie automatisch auf Ihre zuvor geöffnete Arbeitsansicht zurück.
5. Verfällt Ihre Sitzung ungewöhnlich schnell, kontrollieren Sie bitte die Uhrzeitsynchronisation Ihres Betriebssystems.

## What happens next?
Der Server generiert ein neues, kryptografisch signiertes JWT-Token. Dadurch werden alle administrativen Rechte wiederhergestellt und Live-Verbindungen zu Copilot sowie Pipeline-Monitoren reaktiviert.

## Important notes
Die automatische Sitzungsbegrenzung schützt administrative Audit-Werkzeuge wirksam vor unbefugtem Zugriff bei unbeaufsichtigten Endgeräten. Laufende Analysen und Hintergrund-Worker auf dem Server werden durch den Sitzungsablauf im Browser nicht beeinträchtigt und setzen ihre Aufgaben fort. Bereits geladene Ergebnisse bleiben vollständig in der Datenbank erhalten.""",
        },
    },
    # 38. permission-problem
    {
        "category": "troubleshooting",
        "en": {
            "metadata": {
                "id": "permission-problem",
                "version": 1,
                "title": "Resolving Access Denied and Permission Errors",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["global", "admin"],
                "intents": [
                    "access denied error",
                    "http 403 forbidden admin",
                    "permission problem",
                    "cannot open admin screen",
                ],
                "keywords": [
                    "permission",
                    "access denied",
                    "http 403",
                    "forbidden",
                    "admin role",
                    "authorization",
                ],
                "suggested_prompts": [
                    "Why am I getting an Access Denied error on admin screens?",
                    "How do I regain full administrative privileges?",
                ],
                "actions": ["open_account", "open_dashboard"],
                "related_articles": [
                    "login-problem",
                    "session-expired",
                    "admin-safety",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
An Access Denied or HTTP 403 Forbidden error appears when an API request targets an administrative endpoint (such as AI Pipeline Admin or Site Fetch Admin) without valid administrator session credentials.

## Steps
1. Note the specific screen where the permission error occurred.
2. Click on Account in the main menu to inspect your active session profile.
3. If the profile indicates an invalid or unauthenticated state, click Sign Out to clear damaged local session tokens.
4. Log back in using the primary administrator account credentials.
5. Re-navigate to the administrative screen (AI Pipeline Admin or Site Fetch).
6. If the error persists, clear your browser cookies for the domain and sign in again.

## What happens next?
A fresh login replaces invalid session tokens with an authoritative administrator JWT, immediately granting access to all protected administrative endpoints and tools.

## Important notes
GEOlyse uses a single-admin architecture without multi-tenant role delegation. There are no partial or read-only team roles. All platform areas are accessible once authenticated under the primary administrator account.""",
        },
        "de": {
            "metadata": {
                "id": "permission-problem",
                "version": 1,
                "title": "Beheben von Fehlern durch Zugriffsverweigerung",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["global", "admin"],
                "intents": [
                    "zugriff verweigert fehler",
                    "http 403 verboten admin",
                    "berechtigungsproblem",
                    "kann admin-bereich nicht öffnen",
                ],
                "keywords": [
                    "berechtigung",
                    "zugriff verweigert",
                    "http 403",
                    "verboten",
                    "admin-rolle",
                    "autorisierung",
                ],
                "suggested_prompts": [
                    "Warum erhalte ich im Admin-Bereich die Meldung Zugriff verweigert?",
                    "Wie stelle ich volle administrative Berechtigungen wieder her?",
                ],
                "actions": ["open_account", "open_dashboard"],
                "related_articles": [
                    "login-problem",
                    "session-expired",
                    "admin-safety",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Fehlermeldungen wie Zugriff verweigert oder HTTP 403 Forbidden treten auf, wenn eine Anfrage an geschützte administrative Endpunkte (wie KI-Pipeline-Admin oder Site-Fetch) ohne gültiges Administrator-Token gesendet wird.

## Steps
1. Notieren Sie sich die konkrete Ansicht, auf der die Zugriffsverweigerung aufgetreten ist.
2. Öffnen Sie die Kontoverwaltung im linken Hauptmenü, um Ihr aktives Sitzungsprofil zu überprüfen.
3. Weist das Profil einen fehlerhaften Status auf, klicken Sie auf Abmelden, um veraltete lokale Tokens zu bereinigen.
4. Melden Sie sich mit den primären Administrator-Zugangsdaten sorgfältig neu an.
5. Rufen Sie die gewünschte Administrationsseite (KI-Pipeline-Admin oder Site-Fetch) erneut auf.
6. Bleibt der Fehler bestehen, löschen Sie bitte die Cookies Ihres Browsers für die Anwendungsdomain und loggen Sie sich frisch ein.

## What happens next?
Die Neuanmeldung stellt ein frisches Administrator-JWT-Token aus und schaltet sofort alle geschützten Verwaltungsbereiche, Systemgrenzen und Werkzeuge wieder frei.

## Important notes
GEOlyse nutzt ein striktes Single-Admin-Modell ohne mehrstufige Mandanten- oder Leserollen. Es existieren keine eingeschränkten Benutzerkonten; mit dem Administrator-Konto stehen Ihnen grundsätzlich alle Systembereiche uneingeschränkt offen.""",
        },
    },
    # 39. copilot-no-answer
    {
        "category": "troubleshooting",
        "en": {
            "metadata": {
                "id": "copilot-no-answer",
                "version": 1,
                "title": "Resolving Unanswered Copilot Inquiries",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["global", "copilot"],
                "intents": [
                    "copilot no answer",
                    "no verified help content",
                    "copilot cannot answer",
                    "unmatched copilot question",
                ],
                "keywords": [
                    "no answer",
                    "fallback",
                    "unmatched",
                    "grounding",
                    "rephrase",
                    "help booklet",
                ],
                "suggested_prompts": [
                    "Why does Copilot say it has no verified help content?",
                    "How should I rephrase my question to get an answer from Copilot?",
                ],
                "actions": ["open_dashboard"],
                "related_articles": [
                    "copilot-wrong-topic",
                    "ask-a-question",
                    "sources-and-citations",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Copilot responds with "I don't have verified help content for this topic" whenever an inquiry does not match indexed product documentation or when you ask about features outside GEOlyse's domain.

## Steps
1. Review the question you submitted in the chat input.
2. Check whether your question uses non-standard terms; replace them with canonical platform terminology (such as GEO score, Coverage, Citation signals, or Benchmark Cluster).
3. If you asked about a specific project, verify that Copilot is operating in Project Mode rather than Global Mode.
4. Select one of the interactive suggested prompt chips displayed in the drawer to guide your exploration.
5. Re-submit your refined question.

## What happens next?
Using recognized terminology allows the retrieval engine to calculate strong intent and keyword scores, retrieving verified help articles and assembling a detailed answer.

## Important notes
This strict fallback behavior is an intentional safety feature designed to prevent LLM hallucinations. Copilot will never invent fictitious menu routes, non-existent formulas, or unverified analytical capabilities.""",
        },
        "de": {
            "metadata": {
                "id": "copilot-no-answer",
                "version": 1,
                "title": "Beheben von unbeantworteten Copilot-Anfragen",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["global", "copilot"],
                "intents": [
                    "copilot antwortet nicht",
                    "keine verifizierten inhalte",
                    "copilot kann nicht antworten",
                    "unbeantwortete frage copilot",
                ],
                "keywords": [
                    "keine antwort",
                    "rückfall",
                    "ohne treffer",
                    "grounding",
                    "umformulieren",
                    "hilfeheft",
                ],
                "suggested_prompts": [
                    "Warum meldet der Copilot, dass er keine verifizierten Inhalte besitzt?",
                    "Wie formuliere ich meine Frage um, damit der Copilot antwortet?",
                ],
                "actions": ["open_dashboard"],
                "related_articles": [
                    "copilot-wrong-topic",
                    "ask-a-question",
                    "sources-and-citations",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Der Copilot antwortet mit dem Hinweis, dass keine verifizierten Inhalte für dieses Thema vorliegen, wenn eine Frage nicht mit den hinterlegten Hilfeartikeln übereinstimmt oder thematisch außerhalb der Plattform liegt.

## Steps
1. Überprüfen Sie den genauen Wortlaut Ihrer soeben im Chatfenster gestellten Frage.
2. Ersetzen Sie umgangssprachliche Ausdrücke durch offizielle Plattformbegriffe (wie GEO-Score, Coverage, Citation-Signale oder Benchmark-Cluster).
3. Bezog sich die Anfrage auf ein bestimmtes Projekt, stellen Sie sicher, dass der Copilot im Projektmodus und nicht im globalen Modus läuft.
4. Nutzen Sie einen der vorgeschlagenen interaktiven Prompt-Chips in der Leiste, um passende Frageansätze zu finden.
5. Senden Sie Ihre präzisierte Frage erneut über das Eingabefeld ab.

## What happens next?
Durch anerkannte Fachbegriffe erzielt die interne Such-Engine eindeutige Trefferwerte, lädt die verifizierten Dokumente und formuliert eine ausführliche, belegte Antwort mit Quellennachweisen.

## Important notes
Dieses strikte Verhalten ist eine bewusste Sicherheitsmaßnahme gegen KI-Halluzinationen. Der Copilot erfindet niemals Menüpunkte, Formeln oder Analyseverfahren, die im realen System nicht existieren. So bleibt die Beratung stets zuverlässig.""",
        },
    },
    # 40. copilot-wrong-topic
    {
        "category": "troubleshooting",
        "en": {
            "metadata": {
                "id": "copilot-wrong-topic",
                "version": 1,
                "title": "Correcting Misrouted Copilot Responses",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["global", "copilot"],
                "intents": [
                    "copilot wrong topic",
                    "irrelevant copilot answer",
                    "copilot misrouted query",
                    "disambiguate copilot query",
                ],
                "keywords": [
                    "wrong topic",
                    "misrouted",
                    "disambiguation",
                    "clarification",
                    "intent",
                    "precision",
                ],
                "suggested_prompts": [
                    "What should I do if Copilot answers about the wrong feature?",
                    "How do I disambiguate broad search questions in Copilot?",
                ],
                "actions": ["open_dashboard"],
                "related_articles": [
                    "copilot-no-answer",
                    "suggested-prompts",
                    "ask-a-question",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Copilot may misroute an answer when a query is overly concise or uses ambiguous terms (such as "status" or "score") that appear across multiple functional areas like Projects, Analysis, or Benchmarks.

## Steps
1. Read the title of the help article cited at the bottom of Copilot's response.
2. Identify the ambiguity: did you mean Project Status (Active/Archived) or Pipeline Analysis Status (Queued/Running)?
3. Submit a clarifying follow-up message that explicitly states the target domain (for example, "Explain project lifecycle status, not pipeline run status").
4. Alternatively, click one of the suggested prompt chips beneath the answer to jump directly to the intended topic.
5. Review the corrected response.

## What happens next?
The disambiguated prompt triggers high-confidence intent matching against the correct documentation article, replacing irrelevant citations with accurate domain guidance.

## Important notes
Including domain nouns (such as "formal report", "crawl depth", or "benchmark cluster") eliminates ambiguity. In project contexts, specifying the page or PDF name also helps narrow down answers immediately.""",
        },
        "de": {
            "metadata": {
                "id": "copilot-wrong-topic",
                "version": 1,
                "title": "Korrektur von thematisch unpassenden Copilot-Antworten",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["global", "copilot"],
                "intents": [
                    "copilot falsches thema",
                    "irrelevante copilot antwort",
                    "falsch zugeordnete anfrage",
                    "copilot anfrage präzisieren",
                ],
                "keywords": [
                    "falsches thema",
                    "fehlgeleitet",
                    "präzisierung",
                    "begriffsklärung",
                    "absicht",
                    "genauigkeit",
                ],
                "suggested_prompts": [
                    "Was tun, wenn der Copilot über ein falsches Thema antwortet?",
                    "Wie kläre ich mehrdeutige Fragen im Copilot?",
                ],
                "actions": ["open_dashboard"],
                "related_articles": [
                    "copilot-no-answer",
                    "suggested-prompts",
                    "ask-a-question",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Thematische Fehlzuordnungen im Copilot entstehen meist durch sehr kurze oder mehrdeutige Suchbegriffe (wie „Status“ oder „Score“), die in mehreren Systembereichen wie Projekten, Analysen oder Benchmarks gleichzeitig vorkommen.

## Steps
1. Betrachten Sie aufmerksam den Titel des Hilfeartikels, der unter der Copilot-Antwort als Quelle zitiert wird.
2. Erkennen Sie die Begriffsmehrdeutigkeit: Meinten Sie den Projektlebenszyklus-Status (Aktiv/Archiviert) oder den Pipeline-Laufstatus (Warteschlange/Läuft)?
3. Senden Sie eine präzisierende Nachfrage mit klarem Sachbezug ab (z. B.: „Erkläre den Projektlebenszyklus-Status, nicht den Pipeline-Lauf“).
4. Klicken Sie alternativ auf einen passenden Folge-Prompt-Chip direkt unter der Chat-Nachricht.
5. Prüfen Sie die korrigierte Detailantwort mitsamt den aktualisierten Zitaten.

## What happens next?
Die präzisierte Anfrage ermöglicht ein zielgenaues Intent-Matching mit dem richtigen Dokumentationsartikel und liefert exakt die für Ihren Workflow gewünschten Handlungsanweisungen.

## Important notes
Die Nennung konkreter Kontextbegriffe (wie „formaler Bericht“, „Crawltiefe“ oder „Benchmark-Cluster“) verhindert Missverständnisse vollständig. Im Projektmodus empfiehlt sich zudem die Nennung konkreter Seitentitel oder Dokumentnamen.""",
        },
    },
    # 41. contact-support
    {
        "category": "troubleshooting",
        "en": {
            "metadata": {
                "id": "contact-support",
                "version": 1,
                "title": "Escalating Technical Issues and Contacting Support",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["global", "account"],
                "intents": [
                    "contact support",
                    "escalate technical issue",
                    "report bug",
                    "get platform help",
                ],
                "keywords": [
                    "support",
                    "escalation",
                    "bug report",
                    "run id",
                    "logs",
                    "system administrator",
                ],
                "suggested_prompts": [
                    "How do I escalate an unresolvable error to platform support?",
                    "What information should I gather before contacting support?",
                ],
                "actions": ["contact_support", "open_history"],
                "related_articles": [
                    "analysis-failed",
                    "login-problem",
                    "slow-analysis",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
If you encounter persistent pipeline crashes, database anomalies, or infrastructure failures that cannot be resolved through documentation, escalate the incident to your designated system administrator with diagnostic evidence.

## Steps
1. Navigate to the affected screen (such as Analysis History or AI Pipeline Admin).
2. Copy the relevant Pipeline Run UUID or error code displayed in the interface.
3. Take a clear screenshot of any error modals, red status badges, or console traces.
4. Note your active browser version and the exact steps required to reproduce the behavior.
5. Reach out to your institutional IT administrator or support contact using your organization's designated support ticketing channel.
6. Provide the run UUID and diagnostic details in your report.

## What happens next?
The system administrator inspects server-side container logs, database migration tables, and Prefect worker queues to isolate and remediate the underlying technical fault.

## Important notes
Always include the Pipeline Run UUID when reporting audit issues. UUIDs allow administrators to query granular backend execution traces instantly without guessing which project or run encountered the exception.""",
        },
        "de": {
            "metadata": {
                "id": "contact-support",
                "version": 1,
                "title": "Eskalation technischer Probleme und Kontaktaufnahme mit dem Support",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["global", "account"],
                "intents": [
                    "support kontaktieren",
                    "technisches problem eskalieren",
                    "fehler melden",
                    "plattformhilfe anfordern",
                ],
                "keywords": [
                    "support",
                    "eskalation",
                    "fehlerbericht",
                    "lauf-id",
                    "logs",
                    "systemadministrator",
                ],
                "suggested_prompts": [
                    "Wie eskaliere ich ein unlösbares Problem an den Support?",
                    "Welche Angaben werden für eine Supportmeldung benötigt?",
                ],
                "actions": ["contact_support", "open_history"],
                "related_articles": [
                    "analysis-failed",
                    "login-problem",
                    "slow-analysis",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Treten wiederholte Pipeline-Abbrüche, Datenbankfehler oder Serverprobleme auf, die sich nicht über das Handbuch lösen lassen, eskalieren Sie den Vorfall mit aussagekräftigen Diagnosedaten an Ihren Systemadministrator.

## Steps
1. Öffnen Sie die betroffene Ansicht (beispielsweise den Analyse-Verlauf oder KI-Pipeline-Admin).
2. Kopieren Sie die betreffende Pipeline-Run-UUID oder den angezeigten Fehlercode in die Zwischenablage.
3. Erstellen Sie einen aussagekräftigen Screenshot der Fehlermeldung oder des fehlerhaften Statusabzeichens.
4. Notieren Sie die genauen Bedienschritte, die zu dem beobachteten Fehlverhalten geführt haben.
5. Wenden Sie sich über das vorgesehene Ticketsystem Ihrer Organisation an Ihren Administrator oder den technischen Support.
6. Fügen Sie die Run-UUID, Screenshots und Ihre Fehlerbeschreibung der Meldung bei.

## What happens next?
Der Administrator analysiert die Server-Logs, Docker-Container und Prefect-Worker-Queues, um die Ursache im Backend oder der Systeminfrastruktur gezielt zu beheben.

## Important notes
Geben Sie bei Problemen mit Analysen stets die eindeutige Pipeline-Run-UUID an. Anhand dieser Kennung können Administratoren die exakten Fehlerprotokolle im Backend sofort aufrufen, ohne betroffene Projekte mühsam suchen zu müssen.""",
        },
    },
]
