from __future__ import annotations

SCORES_DE = [
    {
        "id": "geo-score-overview",
        "category": "scores",
        "metadata": {
            "id": "geo-score-overview",
            "version": 1,
            "title": "GEO-Score-Übersicht und Leistungsstufen",
            "locale": "de",
            "visibility": "authenticated",
            "contexts": ["scores", "projects", "global"],
            "intents": [
                "geo score skala verstehen",
                "was ist ein guter geo score",
                "geo score bewertungsstufen",
                "gesamtwertung erklärung",
            ],
            "keywords": [
                "geo score",
                "leistungsstufen",
                "gesamtbewertung",
                "punktestand",
                "ki sichtbarkeit",
                "skala",
            ],
            "suggested_prompts": [
                "Was gilt als guter GEO-Score?",
                "Wie sind die GEO-Score-Leistungsstufen definiert?",
                "Wo finde ich die Gesamtbewertung meines Projekts?",
            ],
            "actions": ["open_geo_score", "open_project_overview"],
            "related_articles": ["understand-geo-score", "score-criteria", "low-score"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Der GEO-Score ist ein zusammengesetzter Gesamtwert auf einer Skala von 0 bis 100, der quantifiziert, wie zuverlässig generative KI-Suchmaschinen wie ChatGPT, Perplexity und Gemini Webseiten und Dokumente Ihrer Hochschule erfassen, verstehen und als Quelle zitieren können.

## Steps

1. Wählen Sie Ihr Projekt in der Hauptnavigation aus und öffnen Sie den Reiter **GEO-Score** oder die **Projektübersicht**.
2. Prüfen Sie Ihren Gesamtwert in der zentralen Bewertungskarte.
3. Bestimmen Sie Ihre aktuelle Leistungsstufe: Exzellent (85–100), Stark (70–84), Moderat (50–69) oder Handlungsbedarf (unter 50).
4. Analysieren Sie die Verteilungsgrafik, um festzustellen, wie HTML-Webseiten und PDF-Dokumente zum Gesamtwert beitragen.
5. Konsultieren Sie die Prioritätenliste unterhalb der Punktestandanzeige für unmittelbare Optimierungspotenziale.

## What happens next?

Der ermittelte GEO-Score steuert Ihre redaktionelle Priorisierung im Projekt. Werte im Bereich mit Handlungsbedarf deuten auf strukturelle Barrieren bei der Texterfassung hin, während Werte ab 70 Punkten eine solide Basis für direkte KI-Zitate signalisieren.

## Important notes

- Die Skala von 0 bis 100 aggregiert mehrstufige LLM-Bewertungen aller erfassten HTML-Seiten und analysierten PDF-Auszüge.
- Die Leistungsstufen bieten einen sofortigen Qualitätsvergleich anhand gängiger Retrieval-Standards akademischer Suchmaschinen.
- Der Punktestand aktualisiert sich erst nach vollständigem Abschluss der Synthesestufe einer Analysepipeline; redaktionelle CMS-Anpassungen erfordern eine erneute Analyse.""",
    },
    {
        "id": "understand-geo-score",
        "category": "scores",
        "metadata": {
            "id": "understand-geo-score",
            "version": 1,
            "title": "Berechnung des GEO-Scores verstehen",
            "locale": "de",
            "visibility": "authenticated",
            "contexts": ["scores", "projects"],
            "intents": [
                "wie wird der geo score berechnet",
                "berechnung des geo scores verstehen",
                "faktoren für geo score",
                "zusammensetzung gesamtwert",
            ],
            "keywords": [
                "berechnung",
                "kanonische kriterien",
                "llm evaluation",
                "synthese",
                "gewichtung",
                "aggregation",
            ],
            "suggested_prompts": [
                "Wie berechnet GEOlyse den 0-100 Gesamtwert?",
                "Welche Faktoren fließen in den GEO-Score ein?",
                "Wie beeinflussen Einzelseiten den Projekt-Score?",
            ],
            "actions": ["open_geo_score", "open_project_overview"],
            "related_articles": ["geo-score-overview", "score-criteria", "score-change"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Der GEO-Score wird berechnet, indem alle gecrawlten Webseiten und PDF-Assets anhand der sechs kanonischen Kriterien – Coverage, Evidence, Coherence, Clarity, Authority und Citation – evaluiert und durch mehrstufige LLM-Prüfungen zu einem normalisierten Gesamtwert von 0 bis 100 aggregiert werden.

## Steps

1. Öffnen Sie Ihr Projekt-Dashboard und navigieren Sie zum Reiter **GEO-Score**.
2. Prüfen Sie die **Kriterien-Beitragsmatrix**, um die Punktwerte der sechs Bewertungsdimensionen einzusehen.
3. Klicken Sie auf einzelne Kriterienkarten, um detaillierte Seitenbewertungen und LLM-Begründungen zu untersuchen.
4. Vergleichen Sie die Punkteverteilung zwischen HTML-Webseiten und verlinkten PDF-Dokumenten.
5. Lesen Sie die Synthese-Zusammenfassung, um die Zusammenführung von Einzelbewertungen in das Gesamtergebnis nachzuvollziehen.

## What happens next?

Das genaue Verständnis der Kriterienzusammensetzung erlaubt es Ihnen, gezielt die am schlechtesten bewerteten Säulen anzugehen, wodurch sich Auffindbarkeit und Zitationshäufigkeit rasch steigern lassen.

## Important notes

- Die Berechnung stützt sich auf deterministische Aggregationsalgorithmen, die auf die Evaluationsergebnisse aus Stufe 4 (LLM-Bewertung) angewendet werden.
- Wichtige Einstiegs- und Studiengangsseiten fließen mit höherer Relevanz in die gewichtete Gesamtwertung ein.
- Der Gesamtwert aktualisiert sich ausschließlich bei erfolgreichem Abschluss von Stufe 5 (Synthesestufe) einer Analysepipeline.""",
    },
    {
        "id": "score-criteria",
        "category": "scores",
        "metadata": {
            "id": "score-criteria",
            "version": 1,
            "title": "Die 6 kanonischen GEO-Bewertungskriterien",
            "locale": "de",
            "visibility": "authenticated",
            "contexts": ["scores", "projects"],
            "intents": [
                "was sind die sechs kanonischen kriterien",
                "geo bewertungskriterien",
                "kriterien übersicht",
                "bewertungsdimensionen",
            ],
            "keywords": [
                "kanonische kriterien",
                "coverage",
                "evidence",
                "coherence",
                "clarity",
                "authority",
                "citation",
            ],
            "suggested_prompts": [
                "Welche sechs Kriterien nutzt GEOlyse zur Bewertung?",
                "Wie spiegeln die Kriterien das Verhalten von KI-Suchmaschinen wider?",
                "Wo sehe ich die Aufschlüsselung der einzelnen Kriterien?",
            ],
            "actions": ["open_geo_score", "open_recommendations"],
            "related_articles": ["coverage", "evidence", "citation"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

GEOlyse bewertet Ihre digitale Präsenz anhand von sechs kanonischen Kriterien: Coverage (direkte Beantwortung von Nutzerfragen), Evidence (fundierte Daten und Fakten), Coherence (logischer thematischer Aufbau), Clarity (Verständlichkeit und Formatierung), Authority (institutionelle Fachexpertise) und Citation (strukturierte Zitationssignale und Quellenangaben).

## Steps

1. Öffnen Sie Ihr Projekt-Dashboard und wählen Sie den Reiter **GEO-Score**.
2. Betrachten Sie die Übersicht der **kanonischen Kriterien** mit separaten Werten von 0 bis 100 für jede Dimension.
3. Prüfen Sie **Coverage**, um festzustellen, ob zentrale Fragen von Studieninteressierten vollständig und unmissverständlich beantwortet werden.
4. Kontrollieren Sie **Evidence** bezüglich belegbarer Kennzahlen, Fristen, Studiengangsdaten und konkreter Nachweise.
5. Begutachten Sie **Coherence** und **Clarity** hinsichtlich semantischer Überschriften, logischer Gliederung und Lesbarkeit.
6. Überprüfen Sie **Authority** und **Citation** auf institutionelle Qualifikationsnachweise, Autorenschaft und maschinenlesbare Quellenverweise.

## What happens next?

Jede in einem Kriterium identifizierte Schwachstelle erzeugt automatisch konkrete Handlungsempfehlungen im Aufgabenbereich, gruppiert nach Priorität und betroffenen Webseiten.

## Important notes

- Generative Suchmaschinen wie ChatGPT und Perplexity wägen alle sechs Kriterien ab, um verlässliche Quellen für Zitate auszuwählen.
- Jedes Kriterium fließt unabhängig in die Gesamtwertung ein; eine hohe Formatierungsqualität kann fehlende Fakten nicht ausgleichen.
- Die sechs Bewertungskriterien gelten gleichermaßen für HTML-Webseiten wie für analysierte PDF-Dokumente.""",
    },
    {
        "id": "coverage",
        "category": "scores",
        "metadata": {
            "id": "coverage",
            "version": 1,
            "title": "Kriterium 1: Direkte Informationsabdeckung (Coverage)",
            "locale": "de",
            "visibility": "authenticated",
            "contexts": ["scores", "projects"],
            "intents": [
                "was ist coverage kriterium",
                "coverage score verbessern",
                "direkte informationsabdeckung",
                "fragen von studierenden beantworten",
            ],
            "keywords": [
                "coverage",
                "kanonische kriterien",
                "informationsabdeckung",
                "nutzerintention",
                "studiengänge",
                "zulassung",
            ],
            "suggested_prompts": [
                "Was misst das Kriterium Coverage in GEOlyse?",
                "Wie kann ich den Coverage-Score meines Projekts steigern?",
                "Warum hat meine Webseite eine niedrige Abdeckung erhalten?",
            ],
            "actions": ["open_geo_score", "open_recommendations"],
            "related_articles": ["score-criteria", "content-gaps", "evidence"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Coverage misst, wie umfassend und direkt Ihre Webseiten und Dokumente die zentralen Informationsbedürfnisse und Suchintentionen von Studieninteressierten, Forschenden und Partnern beantworten, ohne dass aufwendiges Weitersuchen erforderlich ist.

## Steps

1. Öffnen Sie den Reiter **GEO-Score** und klicken Sie auf die Kriterienkarte **Coverage**.
2. Überprüfen Sie die analysierten Seiten, sortiert nach dem niedrigsten Coverage-Wert.
3. Analysieren Sie die vom LLM ermittelten Fragen und Intentionen, die auf den Seiten unbeantwortet oder unvollständig blieben.
4. Prüfen Sie, ob essenzielle Angaben wie Bewerbungsfristen, Zulassungsvoraussetzungen, Studiengebühren und Abschlussanforderungen explizit genannt werden.
5. Ergänzen Sie präzise Antworten direkt im einleitenden Textabschnitt und reduzieren Sie reine Marketingaussagen.

## What happens next?

Eine verbesserte Informationsabdeckung schließt inhaltliche Lücken, sodass generative KI-Suchmaschinen vollständige Antworten direkt aus Ihren Texten generieren können, statt externe Portale heranzuziehen.

## Important notes

- KI-Modelle bevorzugen Webseiten, die Kernfragen bereits in den ersten Textabschnitten präzise beantworten.
- Reine Übersichtsseiten mit minimalem Fließtext oder textarmen Bildbannern erzielen regelmäßig niedrige Coverage-Werte.
- Coverage arbeitet Hand in Hand mit Evidence; eine vollständige Antwort erfordert neben Erklärungen auch konkrete Daten.""",
    },
    {
        "id": "evidence",
        "category": "scores",
        "metadata": {
            "id": "evidence",
            "version": 1,
            "title": "Kriterium 2: Faktische Fundierung & Verifizierbare Daten (Evidence)",
            "locale": "de",
            "visibility": "authenticated",
            "contexts": ["scores", "projects"],
            "intents": [
                "was ist evidence kriterium",
                "evidence score verbessern",
                "faktische fundierung",
                "belegbare daten in inhalten",
            ],
            "keywords": [
                "evidence",
                "kanonische kriterien",
                "fakten",
                "datenpunkte",
                "statistiken",
                "verifikation",
            ],
            "suggested_prompts": [
                "Was zeichnet einen hohen Evidence-Wert in GEOlyse aus?",
                "Wie beeinflussen belegbare Fakten KI-Zitate?",
                "Wo finde ich Seiten mit fehlenden Belegen?",
            ],
            "actions": ["open_geo_score", "open_recommendations"],
            "related_articles": ["score-criteria", "coverage", "recommendation-evidence"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Evidence bewertet die faktische Dichte Ihrer Inhalte und prüft, ob qualitative Beschreibungen durch verifizierbare Kennzahlen, exakte Fristen, empirische Statistiken, Akkreditierungsdaten und konkrete Fakten belegt sind.

## Steps

1. Öffnen Sie Ihr Projekt-Dashboard und navigieren Sie zum Reiter **GEO-Score**.
2. Klicken Sie auf die Karte **Evidence**, um die faktische Fundierung über alle Webseiten und PDFs hinweg zu prüfen.
3. Identifizieren Sie Seiten mit unbelegten Pauschalaussagen, etwa Behauptungen über Spitzenforschung ohne konkrete Projektnachweise.
4. Fügen Sie konkrete Datenpunkte ein: Studierendenzahlen, Laborausstattungen, Absolventenquoten und genaue Semestertermine.
5. Ersetzen Sie unbestimmte Formulierungen wie „renommiert“ oder „führend“ durch nachprüfbare Zertifizierungen und Siegel.

## What happens next?

Eine dichte faktische Fundierung liefert generativen Antwortmaschinen belastbare Belege, die sie bedenkenlos als Zitatbasis in ihren Antworten verwenden können.

## Important notes

- Antwortmaschinen wie Perplexity meiden unsubstantiierte Werbetexte und bevorzugen Quellen mit exakten Zahlen und Jahresangaben.
- Prüfungsordnungen, Modulhandbücher und Forschungsberichte tragen stark zum Evidence-Wert bei, wenn sie als maschinenlesbarer Text vorliegen.
- Defizite im Bereich Evidence führen im Aufgabenbereich häufig zu Empfehlungen mit hoher Priorität.""",
    },
    {
        "id": "coherence",
        "category": "scores",
        "metadata": {
            "id": "coherence",
            "version": 1,
            "title": "Kriterium 3: Logische Struktur & Konsistenz (Coherence)",
            "locale": "de",
            "visibility": "authenticated",
            "contexts": ["scores", "projects"],
            "intents": [
                "was ist coherence kriterium",
                "coherence score verbessern",
                "logischer aufbau",
                "inhaltskonsistenz sicherstellen",
            ],
            "keywords": [
                "coherence",
                "kanonische kriterien",
                "struktur",
                "konsistenz",
                "logik",
                "gliederung",
            ],
            "suggested_prompts": [
                "Wie bewertet GEOlyse logische Kohärenz?",
                "Warum ist thematische Konsistenz für KI-Systeme entscheidend?",
                "Wie behebe ich widersprüchliche Angaben auf Webseiten?",
            ],
            "actions": ["open_geo_score", "open_recommendations"],
            "related_articles": ["score-criteria", "clarity", "page-recommendations"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Coherence misst den logischen Aufbau, die thematische Konsistenz und den roten Faden Ihrer Inhalte. Das Kriterium stellt sicher, dass Gedankengänge schlüssig verknüpft sind und keine widersprüchlichen Aussagen zwischen Seiten oder Abschnitten existieren.

## Steps

1. Navigieren Sie im Projekt zum Reiter **GEO-Score** und wählen Sie **Coherence**.
2. Überprüfen Sie Seiten, auf denen das LLM thematische Brüche, widersprüchliche Anforderungen oder unklare Abläufe festgestellt hat.
3. Strukturieren Sie die Texte in aufeinander aufbauende Sinnabschnitte von der allgemeinen Übersicht bis zu Details.
4. Prüfen Sie mehrstufige Abläufe wie Bewerbungsschritte, um Begrifflichkeiten und Fristen seitenübergreifend anzugleichen.
5. Bereinigen Sie veraltete Dokumente und Textpassagen, die aktuellen Regelungen widersprechen.

## What happens next?

Eine hohe Kohärenz verhindert fehlerhafte oder halluzinierte KI-Zusammenfassungen und stellt sicher, dass universitäre Richtlinien von Chatbots korrekt wiedergegeben werden.

## Important notes

- LLMs bewerten Coherence durch Analyse der thematischen Übergänge und Absatzkonsistenz innerhalb der extrahierten Textblöcke.
- Unsaubere Textstrukturen aus komplexen mehrspaltigen HTML-Layouts können den Kohärenzwert unbeabsichtigt senken.
- Einheitliche Bezeichnungen für Studiengänge, Fakultäten und Abschlüsse stärken die seitenübergreifende Kohärenz maßgeblich.""",
    },
    {
        "id": "clarity",
        "category": "scores",
        "metadata": {
            "id": "clarity",
            "version": 1,
            "title": "Kriterium 4: Verständlichkeit & Formatierung (Clarity)",
            "locale": "de",
            "visibility": "authenticated",
            "contexts": ["scores", "projects"],
            "intents": [
                "was ist clarity kriterium",
                "clarity score verbessern",
                "lesbarkeit und formatierung",
                "semantische überschriften struktur",
            ],
            "keywords": [
                "clarity",
                "kanonische kriterien",
                "lesbarkeit",
                "formatierung",
                "überschriften",
                "gliederung",
            ],
            "suggested_prompts": [
                "Was prüft das Kriterium Clarity in GEOlyse?",
                "Wie beeinflussen semantische Überschriften den Wert?",
                "Können fehlerhafte PDFs die Lesbarkeitswertung senken?",
            ],
            "actions": ["open_geo_score", "open_recommendations"],
            "related_articles": ["score-criteria", "coherence", "pdf-recommendations"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Clarity bewertet die sprachliche Verständlichkeit, die syntaktische Klarheit und die formale Gliederung Ihrer Inhalte. Belohnt werden saubere HTML-Überschriftenhierarchien, übersichtliche Aufzählungen und strukturierter Text, den KI-Parser fehlerfrei verarbeiten können.

## Steps

1. Wählen Sie Ihr Projekt aus, öffnen Sie den Reiter **GEO-Score** und klicken Sie auf **Clarity**.
2. Ermitteln Sie Seiten mit unübersichtlichen Bleiwüsten, übermäßigem Amtsdeutsch oder fehlenden Zwischenüberschriften.
3. Gliedern Sie Ihre Inhalte mit semantischen Tags (H1, H2, H3) statt reiner optischer Fettformatierungen.
4. Wandeln Sie lange Schachtelsätze und Aufzählungen in prägnante Listen und tabellarische Übersichten um.
5. Stellen Sie sicher, dass verlinkte PDF-Dateien eine echte, markierbare Textebene besitzen und nicht aus reinen Bildscans bestehen.

## What happens next?

Eine hohe Klarheit ermöglicht es automatisierten Parsern, Kernaussagen exakt zu isolieren und zusammenzufassen, ohne den Kontext in komplexen Tabellen oder verschachtelten Layouts zu verlieren.

## Important notes

- Generative Modelle bevorzugen klar strukturierte, leicht scannbare Texte gegenüber verschachteltem Behördendeutsch.
- Eingescannte PDFs ohne OCR-Textebene erhalten minimale Clarity-Werte, da automatisierte Systeme den Inhalt nicht lesen können.
- Prägnante Leit- und Kernsätze zu Beginn jedes Absatzes steigern sowohl die menschliche Lesbarkeit als auch das maschinelle Verständnis.""",
    },
    {
        "id": "authority",
        "category": "scores",
        "metadata": {
            "id": "authority",
            "version": 1,
            "title": "Kriterium 5: Institutionelle Fachexpertise (Authority)",
            "locale": "de",
            "visibility": "authenticated",
            "contexts": ["scores", "projects"],
            "intents": [
                "was ist authority kriterium",
                "authority score verbessern",
                "institutionelle fachexpertise",
                "akademische qualifikationen nachweisen",
            ],
            "keywords": [
                "authority",
                "kanonische kriterien",
                "expertise",
                "akkreditierung",
                "reputation",
                "hochschulprofil",
            ],
            "suggested_prompts": [
                "Wie ermittelt GEOlyse institutionelle Fachexpertise?",
                "Warum sind Dozentenprofile für den GEO-Score wichtig?",
                "Wie weise ich thematische Autorität gegenüber KI-Modellen nach?",
            ],
            "actions": ["open_geo_score", "open_recommendations"],
            "related_articles": ["score-criteria", "citation", "citation-signals"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Authority misst die nachgewiesene institutionelle Glaubwürdigkeit, wissenschaftliche Expertise, offizielle Akkreditierung und akademische Reputation, die auf Ihren Webseiten und in Publikationen dokumentiert ist.

## Steps

1. Öffnen Sie im Projekt-Dashboard den Reiter **GEO-Score** und klicken Sie auf **Authority**.
2. Prüfen Sie Seiten, bei denen fehlende Autorenangaben, unklare Zuständigkeiten oder fehlende Akkreditierungshinweise bemängelt wurden.
3. Verknüpfen Sie Studiengangsseiten mit aussagekräftigen Profilen der verantwortlichen Professoren und Studiengangsleitungen.
4. Platzieren Sie offizielle Akkreditierungssiegel, ministerielle Zulassungen und Kooperationen gut sichtbar im Text.
5. Verlinken Sie anerkannte Fachpublikationen, Drittmittelprojekte und Patente, die im Kontext des Fachbereichs entstanden sind.

## What happens next?

Eindeutige Expertensignale signalisieren KI-Suchsystemen, dass Ihre Domain eine verlässliche Primärquelle ist, wodurch Ihre Hochschule bevorzugt als fachliche Referenz zitiert wird.

## Important notes

- KI-Suchalgorithmen gewichten fachliche Autorität hoch, um seriöse akademische Angebote von unverifizierten Portalen abzugrenzen.
- Anonyme Studiengangsbeschreibungen ohne Nennung von Ansprechpartnern und Fakultäten erhalten deutlich niedrigere Authority-Werte.
- Offizielle institutionelle Subdomains und nachgewiesene Forschungsschwerpunkte liefern die stärksten Autoritätssignale.""",
    },
    {
        "id": "citation",
        "category": "scores",
        "metadata": {
            "id": "citation",
            "version": 1,
            "title": "Kriterium 6: Strukturierte Zitationssignale (Citation)",
            "locale": "de",
            "visibility": "authenticated",
            "contexts": ["scores", "projects"],
            "intents": [
                "was ist citation kriterium",
                "citation score verbessern",
                "strukturierte zitationssignale",
                "ki zitationsbereitschaft optimieren",
            ],
            "keywords": [
                "citation",
                "kanonische kriterien",
                "quellenangaben",
                "schema",
                "strukturierte daten",
                "referenzen",
            ],
            "suggested_prompts": [
                "Was versteht GEOlyse unter Zitationssignalen?",
                "Wie mache ich Seiten für KI-Zitate zitierfähig?",
                "Warum ist strukturierte Attribution wichtig für KI-Suche?",
            ],
            "actions": ["open_geo_score", "open_recommendations"],
            "related_articles": ["score-criteria", "authority", "citation-signals"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Citation bewertet, wie reibungslos generative KI-Modelle Ihre Aussagen zitieren, referenzieren und verlinken können. Untersucht werden strukturierte Schema-Auszeichnungen, eindeutige Quellenangaben, Veröffentlichungsdaten und zitierfähige Kernaussagen.

## Steps

1. Öffnen Sie Ihr Projekt, navigieren Sie zum Reiter **GEO-Score** und wählen Sie **Citation**.
2. Analysieren Sie Seiten mit schwacher Zitationsbereitschaft hinsichtlich fehlender Datumsangaben oder Quellenlinks.
3. Binden Sie standardisierte Schema.org-Metadaten (wie Course, Article oder EducationalOrganization) in den HTML-Quellcode ein.
4. Formulieren Sie Kernfakten als in sich geschlossene, zitierfähige Aussagesätze, die LLMs direkt als Snippets übernehmen können.
5. Fügen Sie präzise Verweise auf Primärquellen, Amtsblätter und offizielle Richtlinien hinzu.

## What happens next?

Eindeutige Zitationssignale erleichtern es generativen Suchmaschinen, Ihre Inhalte mit anklickbaren Quellennachweisen und Fußnoten in ihren Antworten einzubinden.

## Important notes

- Generative Modelle verlangen belastbare Urhebersignale, bevor sie Fakten in sensiblen akademischen Themenbereichen zitieren.
- Zeitlose Texte ohne Veröffentlichungs- oder Aktualisierungsdatum werden zugunsten datierter Konkurrenzquellen oft übergangen.
- Eine hohe Zitationsbereitschaft korreliert direkt mit dem erfolgreichen Abarbeiten der Aufgaben im Aufgabenbereich.""",
    },
    {
        "id": "low-score",
        "category": "scores",
        "metadata": {
            "id": "low-score",
            "version": 1,
            "title": "Niedrigen GEO-Score analysieren und beheben",
            "locale": "de",
            "visibility": "authenticated",
            "contexts": ["scores", "projects"],
            "intents": [
                "niedrigen geo score verbessern",
                "warum ist mein score niedrig",
                "schlechten score beheben",
                "ursachen für punkteabzug",
            ],
            "keywords": [
                "niedriger score",
                "verbesserung",
                "kanonische kriterien",
                "empfehlungen",
                "informationslücken",
                "fehlende belege",
            ],
            "suggested_prompts": [
                "Warum liegt mein GEO-Score unter 50 Punkten?",
                "Welche Kriterien sollte ich zuerst optimieren?",
                "Wie priorisiere ich Maßnahmen bei einem niedrigen Score?",
            ],
            "actions": ["open_recommendations", "open_geo_score"],
            "related_articles": ["understand-geo-score", "recommendations-overview", "recommendation-priority"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Ein niedriger GEO-Score (unter 50 von 100 Punkten) weist auf erhebliche Schwächen bei den sechs kanonischen Kriterien hin – meist unzureichende Informationsabdeckung, fehlende Zahlenbelege, unlesbare PDF-Dokumente oder fehlende Zitationsdaten.

## Steps

1. Rufen Sie den Reiter **GEO-Score** auf, um festzustellen, welche der sechs Bewertungskriterien die geringsten Punktwerte aufweisen.
2. Untersuchen Sie vorrangig **Coverage** und **Evidence**; hier liegen oft textarme Seiten, fehlende Fristen oder unbelegte Behauptungen vor.
3. Prüfen Sie **Clarity** auf nicht maschinenlesbare Scan-PDFs oder unstrukturierte HTML-Inhalte ohne Überschriften.
4. Wechseln Sie in den Aufgabenbereich (**Empfehlungen**) und aktivieren Sie den Filter **Hohe Priorität**.
5. Setzen Sie die empfohlenen Text- und Strukturanpassungen in Ihrem Redaktionssystem (CMS) um.
6. Starten Sie nach Veröffentlichung der Änderungen eine erneute Analyse über die Projektkopfzeile.

## What happens next?

Die Pipeline bewertet die aktualisierten Webseiten und PDFs erneut nach allen sechs Kriterien, kalkuliert den Punktestand neu und verschiebt erledigte Aufgaben ins Archiv.

## Important notes

- Defizite bei Coverage und Evidence führen zu den stärksten Punktabzügen, da KI-Modelle nach direkten, belegten Antworten suchen.
- Eingebundene Scan-PDFs ohne OCR-Textebene beeinträchtigen die Clarity- und Citation-Werte des gesamten Projekts massiv.
- Punkteänderungen werden erst sichtbar, wenn eine neue Analysepipeline vollständig abgeschlossen wurde.""",
    },
    {
        "id": "score-change",
        "category": "scores",
        "metadata": {
            "id": "score-change",
            "version": 1,
            "title": "Veränderungen des GEO-Scores verstehen",
            "locale": "de",
            "visibility": "authenticated",
            "contexts": ["scores", "projects"],
            "intents": [
                "warum ändert sich der geo score",
                "score nach analyse gesunken",
                "ursachen für punkteveränderung",
                "analyse durchläufe vergleichen",
            ],
            "keywords": [
                "score änderung",
                "punkteabfall",
                "punktezunahme",
                "crawl erweiterung",
                "inhaltsänderungen",
                "vergleich",
            ],
            "suggested_prompts": [
                "Warum hat sich mein GEO-Score nach dem letzten Durchlauf verändert?",
                "Was führte zum plötzlichen Absinken meines Werts?",
                "Wie wirken sich neu gecrawlte URLs auf den Score aus?",
            ],
            "actions": ["open_geo_score", "open_history"],
            "related_articles": ["score-history", "score-update-timing", "reanalyze-after-fix"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Veränderungen des GEO-Scores zwischen zwei Analyseläufen spiegeln vorgenommene Inhaltsüberarbeitungen wider, resultieren aus einer Ausweitung des Crawl-Umfangs (z. B. Erfassung minderwertiger Unterseiten) oder zeigen die erfolgreiche Umsetzung von Empfehlungen.

## Steps

1. Öffnen Sie Ihr Projekt-Dashboard und navigieren Sie zum Reiter **GEO-Score**.
2. Klicken Sie auf die Karte **Score-Verlauf**, um die Differenz zwischen dem aktuellen und früheren Durchläufen einzusehen.
3. Wechseln Sie in den Bereich **Verlauf**, um die Anzahl erfasster Webseiten und PDFs zwischen den Durchläufen zu vergleichen.
4. Prüfen Sie, ob neue URL-Pfade unfertige Seiten, Vorlagen oder unformatierte PDF-Dateien in den Analysebereich eingebracht haben.
5. Kontrollieren Sie im Aufgabenbereich, ob gelöste Aufgaben verifiziert oder mangels Nachweisen wiedereröffnet wurden.

## What happens next?

Die Analyse der Punktdifferenzen hilft Ihnen zu überprüfen, ob redaktionelle Maßnahmen die gewünschte Wirkung zeigten oder ob neu erfasste Seiten den Gesamtschnitt senken.

## Important notes

- Eine Erhöhung der Crawl-Grenzen kann den Gesamtwert temporär drücken, wenn dabei inhaltsarme Nebenbereiche erfasst werden.
- Werden Fristen, Zahlen oder Dozentennamen gelöscht, führt dies zu einem direkten Abfall der Evidence- und Authority-Werte.
- Nicht abgeschlossene oder abgebrochene Analyseläufe verändern den gespeicherten Punktestand nicht.""",
    },
    {
        "id": "score-history",
        "category": "scores",
        "metadata": {
            "id": "score-history",
            "version": 1,
            "title": "Verlauf und historische Entwicklung des GEO-Scores",
            "locale": "de",
            "visibility": "authenticated",
            "contexts": ["scores", "projects"],
            "intents": [
                "score verlauf einsehen",
                "historische entwicklung verfolgen",
                "score veränderung im zeitverlauf",
                "vorherige analysen vergleichen",
            ],
            "keywords": [
                "score verlauf",
                "zeitstrahl",
                "trendkurve",
                "fortschritt",
                "analysehistorie",
                "revisionssicher",
            ],
            "suggested_prompts": [
                "Wo finde ich den historischen Punkteverlauf meines Projekts?",
                "Wie vergleiche ich meinen aktuellen Score mit früheren Audits?",
                "Kann ich Kriterienwerte aus älteren Läufen einsehen?",
            ],
            "actions": ["open_history", "open_geo_score"],
            "related_articles": ["score-change", "score-update-timing", "geo-score-overview"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Der Score-Verlauf dokumentiert die zeitliche Entwicklung Ihres GEO-Gesamtwerts und der einzelnen Kriterienbewertungen über alle abgeschlossenen Analyseläufe hinweg und dient als nachvollziehbarer Nachweis Ihrer Optimierungsmaßnahmen.

## Steps

1. Öffnen Sie Ihr Projekt-Dashboard und navigieren Sie zum Reiter **Verlauf** oder wählen Sie **Score-Verlauf** im GEO-Score-Bereich.
2. Analysieren Sie das interaktive Verlaufsdiagramm, das die Entwicklung der Gesamtpunktzahl über alle Prüfzeitpunkte abbildet.
3. Klicken Sie auf einen historischen Durchlaufknoten, um die vollständige Kriterienaufschlüsselung jenes Zeitpunkts anzuzeigen.
4. Vergleichen Sie den Trendverlauf mit wichtigen Meilensteinen, wie Website-Relaunches oder redaktionellen Überarbeitungsphasen.
5. Exportieren Sie historische Auditdaten über den Reiter Berichte für Gremien und Leitungsberichte.

## What happens next?

Das Nachverfolgen der historischen Trendkurve belegt den Erfolg Ihrer SEO- und GEO-Investitionen und deckt strukturelle Einbrüche sofort auf.

## Important notes

- Jeder Datenpunkt auf der Verlaufsachse entspricht einem regulär abgeschlossenen Analyselauf inklusive beendeter Synthesestufe.
- Fehlgeschlagene oder vorzeitig abgebrochene Läufe erzeugen keine Datenpunkte und beeinflussen die Trendkurve nicht.
- Historische Prüfläufe bleiben dauerhaft im Projektarbeitsbereich gespeichert und werden durch neue Durchläufe nicht überschrieben.""",
    },
    {
        "id": "score-update-timing",
        "category": "scores",
        "metadata": {
            "id": "score-update-timing",
            "version": 1,
            "title": "Zeitpunkt und Ablauf der Score-Aktualisierung",
            "locale": "de",
            "visibility": "authenticated",
            "contexts": ["scores", "projects"],
            "intents": [
                "wann aktualisiert sich der score",
                "warum ändert sich punktzahl nicht sofort",
                "zeitpunkt der score berechnung",
                "pipeline abschluss und punktestand",
            ],
            "keywords": [
                "aktualisierungszeitpunkt",
                "synthesestufe",
                "pipeline abschluss",
                "neuberechnung",
                "re-analyse",
                "metriken",
            ],
            "suggested_prompts": [
                "Warum aktualisiert sich mein Score nach Webseiten-Änderungen nicht sofort?",
                "In welcher Phase der Pipeline werden die Scores errechnet?",
                "Wie lange dauert es, bis ein neuer GEO-Score sichtbar ist?",
            ],
            "actions": ["open_history", "start_analysis"],
            "related_articles": ["score-change", "score-history", "reanalyze-after-fix"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

GEO-Scores aktualisieren sich nicht in Echtzeit bei Bearbeitung Ihrer Webseiten im CMS; die Neuberechnung erfolgt ausschließlich nach vollständigem Durchlauf von Stufe 5 (Synthesestufe) einer GEOlyse-Analysepipeline.

## Steps

1. Nehmen Sie die gewünschten Text-, Struktur- oder Metadaten-Anpassungen in Ihrem externen CMS vor und veröffentlichen Sie diese.
2. Wechseln Sie in Ihr GEOlyse-Projekt und stellen Sie sicher, dass keine andere Analyse aktiv ist.
3. Starten Sie eine Analyse über die Schaltfläche **Analyse starten** in der Projektkopfzeile oder wählen Sie eine gezielte Seitenanalyse im Aufgabenbereich.
4. Verfolgen Sie den Pipeline-Fortschritt über die fünf Phasen: Discovery, Extraktion, PDF-Verarbeitung, LLM-Evaluation und Synthese.
5. Aktualisieren Sie nach Abschluss des Laufs die Ansicht im Reiter **GEO-Score**.

## What happens next?

In Stufe 5 fasst der Synthese-Worker die Einzelbewertungen aller Seiten zusammen, berechnet die Kriterienmittelwerte neu und speichert die finalen Metriken in der Datenbank.

## Important notes

- Änderungen im externen CMS haben keinerlei Auswirkungen auf das GEOlyse-Dashboard, bis der Crawler die Seiten erneut erfasst und bewertet.
- Schlägt eine Pipeline fehl oder wird abgebrochen, bleibt der vorherige Punktestand unverändert gültig.
- Vollständige Projektdurchläufe dauern je nach URL-Limit, PDF-Anzahl und OCR-Umfang typischerweise zwischen 5 und 25 Minuten.""",
    },
    {
        "id": "page-and-pdf-score-impact",
        "category": "scores",
        "metadata": {
            "id": "page-and-pdf-score-impact",
            "version": 1,
            "title": "Gewichtung und Einfluss von Webseiten und PDFs",
            "locale": "de",
            "visibility": "authenticated",
            "contexts": ["scores", "projects"],
            "intents": [
                "einfluss von webseiten und pdfs",
                "wie wirken sich pdfs auf geo score aus",
                "gewichtung von dokumenten im score",
                "pdf evaluation einfluss",
            ],
            "keywords": [
                "pdf einfluss",
                "seitengewichtung",
                "dokumentenbewertung",
                "textblöcke",
                "ocr",
                "gesamtwertung",
            ],
            "suggested_prompts": [
                "Wie stark beeinflussen PDF-Dokumente den GEO-Score?",
                "Werden HTML-Webseiten stärker gewichtet als PDFs?",
                "Warum hat ein unlesbares PDF mein Projektergebnis verschlechtert?",
            ],
            "actions": ["open_geo_score", "open_recommendations"],
            "related_articles": ["page-recommendations", "pdf-recommendations", "understand-geo-score"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Sowohl HTML-Webseiten als auch verarbeitete PDF-Dokumente fließen direkt in den GEO-Gesamtwert ein. Die jeweilige Gewichtung richtet sich nach inhaltlicher Tiefe, Anzahl der extrahierten Textblöcke und der Relevanz für Nutzeranfragen.

## Steps

1. Öffnen Sie in Ihrem Projekt den Reiter **GEO-Score** und suchen Sie den Bereich **Beitrag nach Dokumenttyp**.
2. Vergleichen Sie die Teilwertkarten für HTML-Webseiten und PDF-Dokumente.
3. Prüfen Sie das Mengenverhältnis zwischen analysierten Webseiten und per OCR verarbeiteten PDF-Dateien.
4. Identifizieren Sie leistungsschwache PDF-Dateien, die keine markierbare Textebene oder unstrukturierte Tabellen enthalten.
5. Optimieren Sie vorrangig stark genutzte Modulhandbücher, Prüfungsordnungen und Studienführer mit hoher inhaltlicher Tragweite.

## What happens next?

Die gemeinsame Optimierung von HTML- und PDF-Ressourcen stellt sicher, dass KI-Suchmaschinen beim Zugriff auf universitäre Richtlinien und Handbücher maschinenlesbare Inhalte vorfinden.

## Important notes

- Im universitären Umfeld enthalten PDFs oft unverzichtbare Fakten (Studienverlaufspläne, Fristen, Gebühren) und besitzen daher hohes Gewicht.
- Ein einziges fehlerhaftes oder nicht per OCR lesbares PDF kann die Werte für Clarity und Evidence im gesamten Projekt spürbar senken.
- PDFs durchlaufen vor der LLM-Evaluation spezialisierte Textextraktions- und OCR-Pipelinestufen.""",
    },
]
