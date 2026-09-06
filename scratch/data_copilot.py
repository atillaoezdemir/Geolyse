"""Data definitions for the 13 Copilot product help topics in English and German."""
from __future__ import annotations

COPILOT_ARTICLES = [
    # 12. copilot-overview
    {
        "category": "copilot",
        "en": {
            "metadata": {
                "id": "copilot-overview",
                "version": 1,
                "title": "GEOlyse Copilot Assistant Overview",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["global", "copilot"],
                "intents": [
                    "copilot overview",
                    "use ai assistant",
                    "what can copilot do",
                    "copilot features",
                ],
                "keywords": [
                    "copilot",
                    "assistant",
                    "drawer",
                    "chat",
                    "retrieval",
                    "actions",
                ],
                "suggested_prompts": [
                    "What can GEOlyse Copilot do for me?",
                    "How do I open and use Copilot?",
                ],
                "actions": ["open_dashboard"],
                "related_articles": [
                    "global-and-project-copilot",
                    "ask-a-question",
                    "copilot-limitations",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
GEOlyse Copilot is an intelligent assistant integrated into the platform interface. It answers questions about platform workflows, explains GEO score criteria, retrieves specific page findings, and proposes executable workflow actions.

## Steps
1. Click the Copilot button in the top navigation header or click the floating toggle icon.
2. The Copilot drawer slides open smoothly from the right side of your workspace.
3. Review the active context indicator displaying whether Copilot is running in Global Mode or Project Mode.
4. Type your question in the message input field or click one of the interactive suggested prompt chips.
5. Review the structured response, verified documentation citations, and interactive action buttons.

## What happens next?
Copilot retrieves verified product help articles and live project database records to assemble an authoritative, cited answer. If relevant, it suggests clickable navigation buttons or pending actions.

## Important notes
Copilot responses are grounded in verified documentation and project data snapshots. If documentation does not cover your inquiry, Copilot explicitly declines rather than hallucinating features. Destructive operations like project deletion or password changes cannot be performed through Copilot.""",
        },
        "de": {
            "metadata": {
                "id": "copilot-overview",
                "version": 1,
                "title": "Übersicht über den GEOlyse-Copilot-Assistenten",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["global", "copilot"],
                "intents": [
                    "copilot übersicht",
                    "ki-assistent nutzen",
                    "was kann copilot",
                    "copilot funktionen",
                ],
                "keywords": [
                    "copilot",
                    "assistent",
                    "seitenleiste",
                    "chat",
                    "hilfe",
                    "aktionen",
                ],
                "suggested_prompts": [
                    "Was kann der GEOlyse-Copilot für mich tun?",
                    "Wie öffne und bediene ich den Copilot?",
                ],
                "actions": ["open_dashboard"],
                "related_articles": [
                    "global-and-project-copilot",
                    "ask-a-question",
                    "copilot-limitations",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Der GEOlyse-Copilot ist ein intelligenter, direkt in die Benutzeroberfläche integrierter Assistent. Er beantwortet Fragen zu Plattformfunktionen, erläutert GEO-Score-Kriterien, ruft Seitenergebnisse ab und schlägt ausführbare Arbeitsaktionen vor.

## Steps
1. Klicken Sie auf die Copilot-Schaltfläche in der oberen Kopfzeile oder nutzen Sie das schwebende Chat-Symbol.
2. Die Copilot-Seitenleiste öffnet sich auf der rechten Seite Ihres Bildschirms.
3. Beachten Sie das Kontext-Badge, das anzeigt, ob der Copilot im globalen Modus oder im Projektmodus aktiv ist.
4. Formulieren Sie Ihre Frage im Eingabefeld oder klicken Sie auf einen der vorgeschlagenen Prompt-Chips.
5. Prüfen Sie die strukturierte Antwort, die verifizierten Quellennachweise sowie interaktive Navigationsschaltflächen.

## What happens next?
Der Copilot durchsucht die verifizierten Hilfeartikel sowie Live-Projektdaten und formuliert eine fundierte, belegte Antwort. Bei Bedarf bietet er direkt anklickbare Navigations- oder Aktionsschaltflächen an.

## Important notes
Alle Antworten des Copilot stützen sich strikt auf verifizierte Dokumentation und tatsächliche Projektdaten. Gibt es keine gesicherten Informationen, weist der Copilot transparent darauf hin, anstatt Funktionen zu erfinden. Destruktive Aktionen wie das Löschen von Projekten sind ausgeschlossen.""",
        },
    },
    # 13. global-and-project-copilot
    {
        "category": "copilot",
        "en": {
            "metadata": {
                "id": "global-and-project-copilot",
                "version": 1,
                "title": "Global Versus Project-Scoped Copilot Modes",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["global", "copilot"],
                "intents": [
                    "global vs project copilot",
                    "copilot context mode",
                    "switch copilot scope",
                    "project specific assistant",
                ],
                "keywords": [
                    "global copilot",
                    "project copilot",
                    "scope",
                    "context",
                    "mode",
                    "isolation",
                ],
                "suggested_prompts": [
                    "What is the difference between Global and Project Copilot?",
                    "How does Copilot know which project I am viewing?",
                ],
                "actions": ["open_dashboard", "open_projects"],
                "related_articles": [
                    "copilot-overview",
                    "copilot-conversation-history",
                    "pending-actions",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Copilot operates in two distinct modes: Global Mode for cross-project guidance, general platform help, and benchmark insights; and Project-Scoped Mode for in-depth analysis of a specific website audit and its pages.

## Steps
1. Observe the badge displayed at the top of the Copilot drawer.
2. When navigating the Global Dashboard, Benchmarks, or Tasks, Copilot activates Global Mode.
3. Click into any specific project from the Projects catalog.
4. The badge automatically changes to Project Mode, showing the active project name.
5. Ask questions relevant to that website's crawl data, criteria scores, or linked PDF findings.
6. Return to the global dashboard to resume general platform inquiries.

## What happens next?
In Project Mode, queries query database models belonging exclusively to that project ID. In Global Mode, responses focus on platform-wide concepts and comparative cluster benchmarks.

## Important notes
Project-specific mutation actions (such as triggering an audit or marking recommendations completed) are only available in Project-Scoped Mode. Conversation histories remain isolated between different project scopes.""",
        },
        "de": {
            "metadata": {
                "id": "global-and-project-copilot",
                "version": 1,
                "title": "Globaler Modus im Vergleich zum projektbezogenen Copilot",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["global", "copilot"],
                "intents": [
                    "globaler vs projekt copilot",
                    "copilot kontextmodus",
                    "copilot bereich wechseln",
                    "projektspezifischer assistent",
                ],
                "keywords": [
                    "globaler copilot",
                    "projekt copilot",
                    "bereich",
                    "kontext",
                    "modus",
                    "isolation",
                ],
                "suggested_prompts": [
                    "Worin liegt der Unterschied zwischen globalem und projektbezogenem Copilot?",
                    "Woher weiß der Copilot, welches Projekt ich gerade ansehe?",
                ],
                "actions": ["open_dashboard", "open_projects"],
                "related_articles": [
                    "copilot-overview",
                    "copilot-conversation-history",
                    "pending-actions",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Der Copilot arbeitet in zwei Betriebsmodi: Der globale Modus bietet übergreifende Orientierung, allgemeine Hilfe und Benchmark-Analysen; der projektbezogene Modus liefert detaillierte Einblicke in ein spezifisches Projektaudit und dessen Einzelseiten.

## Steps
1. Achten Sie auf die Statusplakette ganz oben in der Copilot-Seitenleiste.
2. Befinden Sie sich auf dem globalen Dashboard, in Benchmarks oder Aufgaben, ist der Globale Modus aktiv.
3. Öffnen Sie ein konkretes Projekt aus der Projektliste.
4. Die Plakette wechselt automatisch auf Projektmodus und blendet den Projektnamen ein.
5. Stellen Sie gezielte Fragen zu Crawl-Ergebnissen, Kriteriennoten oder PDF-Befunden dieser Webseite.
6. Kehren Sie zum Haupt-Dashboard zurück, um wieder allgemeine Fragen zu stellen.

## What happens next?
Im Projektmodus bezieht der Copilot seine Antworten ausschließlich aus den Daten dieser Projekt-ID. Im globalen Modus stehen allgemeine Konzepte und clusterübergreifende Vergleiche im Vordergrund.

## Important notes
Projektspezifische Aktionen (wie das Starten einer Analyse oder das Aktualisieren von Empfehlungen) stehen nur im projektbezogenen Modus zur Verfügung. Konversationsverläufe werden zwischen Projekten sauber getrennt.""",
        },
    },
    # 14. ask-a-question
    {
        "category": "copilot",
        "en": {
            "metadata": {
                "id": "ask-a-question",
                "version": 1,
                "title": "Asking Copilot Questions and Formulating Queries",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["global", "copilot"],
                "intents": [
                    "ask copilot a question",
                    "formulate queries",
                    "search product help",
                    "chat with copilot",
                ],
                "keywords": [
                    "question",
                    "query",
                    "chat",
                    "search",
                    "prompts",
                    "clarification",
                ],
                "suggested_prompts": [
                    "How should I phrase my questions to Copilot?",
                    "Can I ask about specific score drops or crawl errors?",
                ],
                "actions": ["open_dashboard"],
                "related_articles": [
                    "sources-and-citations",
                    "suggested-prompts",
                    "copilot-no-answer",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
You can ask Copilot conversational questions in plain English or German. Phrasing queries with specific platform terms—such as canonical criteria names, audit statuses, or UI screen titles—produces fast, highly accurate answers.

## Steps
1. Open the Copilot drawer by clicking the chat icon.
2. Click into the message input field at the bottom of the drawer.
3. Formulate your question clearly, mentioning the relevant concept (for example, "Why is my Evidence score lower than Coverage?" or "How do I configure crawl limits?").
4. Press Enter or click the Send arrow button.
5. Review Copilot's response, inspecting embedded action buttons and citation pills.

## What happens next?
The intent matcher and semantic retrieval system locate the most relevant product documentation and project database records, injecting verified context into the response generator.

## Important notes
Keep inquiries focused on one topic at a time. Broad or ambiguous single-word queries (such as "score" or "status") may prompt Copilot to provide disambiguation options or suggested follow-up chips rather than a single direct answer.""",
        },
        "de": {
            "metadata": {
                "id": "ask-a-question",
                "version": 1,
                "title": "Fragen an den Copilot stellen und Abfragen formulieren",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["global", "copilot"],
                "intents": [
                    "frage an copilot stellen",
                    "abfragen formulieren",
                    "produkthilfe suchen",
                    "mit copilot chatten",
                ],
                "keywords": [
                    "fragen",
                    "abfrage",
                    "chat",
                    "suche",
                    "prompts",
                    "präzisierung",
                ],
                "suggested_prompts": [
                    "Wie formuliere ich Fragen an den Copilot am besten?",
                    "Kann ich gezielt nach Notenabfällen oder Crawl-Fehlern fragen?",
                ],
                "actions": ["open_dashboard"],
                "related_articles": [
                    "sources-and-citations",
                    "suggested-prompts",
                    "copilot-no-answer",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Sie können dem Copilot Fragen in natürlichem Deutsch oder Englisch stellen. Die Verwendung präziser Fachbegriffe—wie kanonische Kriteriennamen, Audit-Zustände oder Menünamen—führt zu besonders schnellen und exakten Antworten.

## Steps
1. Öffnen Sie die Copilot-Seitenleiste über das Chat-Symbol in der oberen Leiste.
2. Klicken Sie in das Texteingabefeld am unteren Rand der Seitenleiste.
3. Formulieren Sie Ihr Anliegen eindeutig (beispielsweise: „Warum liegt mein Evidence-Wert unter dem Coverage-Wert?“ oder „Wie passe ich Crawl-Tiefen an?“).
4. Drücken Sie die Eingabetaste oder klicken Sie auf den Senden-Pfeil.
5. Begutachten Sie die gelieferte Antwort mitsamt Quellennachweisen und Navigationsbuttons.

## What happens next?
Das System gleicht Ihre Eingabe mit verifizierten Hilfeartikeln und aktiven Projektdaten ab, bindet den passenden Kontext ein und erzeugt eine fundierte Antwort.

## Important notes
Konzentrieren Sie sich pro Nachricht auf ein einzelnes Thema. Zu allgemeine Ein-Wort-Anfragen (wie „Note“ oder „Status“) veranlassen den Copilot dazu, Klärungsoptionen oder Auswahlchips anzubieten, anstatt eine direkte Detailantwort zu liefern.""",
        },
    },
    # 15. sources-and-citations
    {
        "category": "copilot",
        "en": {
            "metadata": {
                "id": "sources-and-citations",
                "version": 1,
                "title": "Verified Sources and Citations in Copilot Answers",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["global", "copilot"],
                "intents": [
                    "copilot citations",
                    "verified sources",
                    "trace answer sources",
                    "source attribution",
                ],
                "keywords": [
                    "citations",
                    "sources",
                    "verification",
                    "evidence",
                    "attribution",
                    "help booklet",
                ],
                "suggested_prompts": [
                    "How do I know Copilot's answers are accurate?",
                    "Where do the citations at the bottom of the answer lead?",
                ],
                "actions": ["open_dashboard"],
                "related_articles": [
                    "ask-a-question",
                    "copilot-overview",
                    "copilot-wrong-topic",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Every informative response delivered by Copilot includes verified source citations pointing directly to official help articles and factual project audit records, guaranteeing operational transparency and verifiable guidance.

## Steps
1. Submit an inquiry regarding platform workflows, score definitions, or specific page audit findings.
2. Read the synthesized answer presented in the active chat bubble.
3. Scroll to the Sources footer section located immediately beneath the answer text.
4. Review the interactive source badges listing referenced help articles, criteria guides, and page findings.
5. Click on any citation badge to open the corresponding documentation article or jump directly to the cited page inspection view.

## What happens next?
Clicking a citation smoothly opens the referenced help article or research tab, allowing you to examine underlying rubrics, scoring formulas, or raw page evidence excerpts in full detail.

## Important notes
GEOlyse Copilot enforces a strict grounding invariant: if no verified documentation or database record supports an answer, Copilot informs you that verified content is unavailable rather than fabricating instructions. This design guarantees that administrative actions and score interpretations are always grounded in verified system realities.""",
        },
        "de": {
            "metadata": {
                "id": "sources-and-citations",
                "version": 1,
                "title": "Verifizierte Quellen und Zitate in Copilot-Antworten",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["global", "copilot"],
                "intents": [
                    "copilot quellenangaben",
                    "verifizierte quellen",
                    "antwortursprung prüfen",
                    "quellenbelege anzeigen",
                ],
                "keywords": [
                    "zitate",
                    "quellen",
                    "verifikation",
                    "belege",
                    "nachweis",
                    "hilfeheft",
                ],
                "suggested_prompts": [
                    "Woher weiß ich, dass die Antworten des Copilot korrekt sind?",
                    "Wohin führen die Quellennachweise unter der Antwort?",
                ],
                "actions": ["open_dashboard"],
                "related_articles": [
                    "ask-a-question",
                    "copilot-overview",
                    "copilot-wrong-topic",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Jede fundierte Antwort des Copilot enthält verifizierte Quellennachweise, die direkt auf offizielle Hilfeartikel und tatsächliche Audit-Datensätze verweisen. Dies garantiert lückenlose Nachvollziehbarkeit und transparente Hilfestellungen.

## Steps
1. Senden Sie eine konkrete Anfrage zu Plattformabläufen, Score-Definitionen oder Analyseergebnissen.
2. Lesen Sie die formulierte Antwort in der Nachrichtenblase aufmerksam durch.
3. Blicken Sie auf den Bereich Quellen direkt unterhalb des bereitgestellten Antworttextes.
4. Betrachten Sie die interaktiven Quellennachweise für referenzierte Hilfeartikel oder gefundene Seitenbefunde.
5. Klicken Sie auf ein Quellensymbol, um den betreffenden Hilfeartikel zu öffnen oder zur zitierten Seitenansicht zu springen.

## What happens next?
Beim Anklicken eines Quellennachweises öffnet die Plattform den zugehörigen Dokumentationsartikel oder führt Sie direkt in die Research-Detailansicht mit dem exakten Textbeleg und den ermittelten Kriterienwerten.

## Important notes
Der Copilot folgt einer strikten Grounding-Vorgabe: Findet das System keine verifizierten Belege in den Hilfeartikeln oder Projektdaten, weist es offen darauf hin, anstatt Vermutungen oder fehlerhafte Handlungsanweisungen zu erzeugen. Dadurch wird sichergestellt, dass Sie sich jederzeit auf Richtigkeit und Belastbarkeit der Aussagen verlassen können.""",
        },
    },
    # 16. navigation-actions
    {
        "category": "copilot",
        "en": {
            "metadata": {
                "id": "navigation-actions",
                "version": 1,
                "title": "Interactive Navigation Actions in Copilot",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["global", "copilot"],
                "intents": [
                    "navigation actions",
                    "quick jump buttons",
                    "open screen from copilot",
                    "copilot action buttons",
                ],
                "keywords": [
                    "navigation",
                    "actions",
                    "buttons",
                    "deep link",
                    "routing",
                    "registry",
                ],
                "suggested_prompts": [
                    "How do navigation action buttons work in Copilot?",
                    "Can Copilot take me directly to the settings page?",
                ],
                "actions": ["open_dashboard", "open_projects"],
                "related_articles": [
                    "pending-actions",
                    "confirm-or-cancel-action",
                    "suggested-prompts",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Copilot embeds interactive navigation action buttons directly inside chat messages. These buttons allow you to jump instantly to relevant platform screens—such as Analysis History, Project Settings, or Benchmarks—without searching through navigation menus.

## Steps
1. Ask Copilot where to locate a specific configuration setting, report view, or score dashboard.
2. Examine the response for branded action buttons displayed immediately beneath the message text (for example, Open project settings or Open analysis history).
3. Click the navigation action button that corresponds to your intended task.
4. The main workspace view transitions immediately to the target platform screen.
5. Your open Copilot session remains active in the side drawer, allowing you to continue asking follow-up questions seamlessly.

## What happens next?
The client-side router navigates to the resolved screen path, pre-selecting relevant tabs and automatically applying active project filters where appropriate.

## Important notes
All navigation action buttons conform strictly to the platform Action Registry, ensuring they always point to valid, authorized application routes. In Project Mode, links automatically embed the current project identifier, preventing routing errors or missing context.""",
        },
        "de": {
            "metadata": {
                "id": "navigation-actions",
                "version": 1,
                "title": "Interaktive Navigationsaktionen im Copilot",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["global", "copilot"],
                "intents": [
                    "navigationsaktionen",
                    "schnellsprung-buttons",
                    "seite aus copilot öffnen",
                    "copilot aktionsschaltflächen",
                ],
                "keywords": [
                    "navigation",
                    "aktionen",
                    "schaltflächen",
                    "direktlink",
                    "routing",
                    "registry",
                ],
                "suggested_prompts": [
                    "Wie funktionieren die Navigationsbuttons im Copilot?",
                    "Kann der Copilot mich direkt zur Einstellungsseite leiten?",
                ],
                "actions": ["open_dashboard", "open_projects"],
                "related_articles": [
                    "pending-actions",
                    "confirm-or-cancel-action",
                    "suggested-prompts",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Der Copilot bindet interaktive Navigationsschaltflächen direkt in seine Nachrichten ein. Damit springen Sie mit einem Klick auf relevante Plattformseiten—wie Analyse-Verlauf, Einstellungen oder Benchmarks—ohne manuelle Menüsuche.

## Steps
1. Fragen Sie den Copilot, wo sich eine bestimmte Einstellung, ein Bericht oder eine Notenübersicht befindet.
2. Beachten Sie die unter dem Antworttext angezeigten Aktionsschaltflächen (wie etwa „Projekteinstellungen öffnen“ oder „Analyse-Verlauf öffnen“).
3. Klicken Sie auf den gewünschten Navigationsbutton für Ihren nächsten Arbeitsschritt.
4. Der Hauptarbeitsbereich wechselt sofort und flüssig zur angeforderten Bildschirmansicht.
5. Ihre Copilot-Sitzung bleibt in der rechten Leiste geöffnet, sodass Sie nahtlos weitere Fragen stellen können.

## What happens next?
Das Router-System wechselt zur Zielansicht, öffnet den relevanten Reiter und wendet eventuelle Filter für das aktive Projekt automatisch im Hintergrund an.

## Important notes
Alle Navigationsbuttons entstammen der offiziellen Action-Registry der Plattform. Dadurch ist sichergestellt, dass Links stets gültig und berechtigt sind. Im Projektmodus wird die ID des aktuellen Projekts automatisch in die Zieladresse integriert.""",
        },
    },
    # 17. suggested-prompts
    {
        "category": "copilot",
        "en": {
            "metadata": {
                "id": "suggested-prompts",
                "version": 1,
                "title": "Using Suggested Follow-Up Prompt Chips",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["global", "copilot"],
                "intents": [
                    "suggested prompts",
                    "follow up chips",
                    "quick question chips",
                    "prompt recommendations",
                ],
                "keywords": [
                    "suggested prompts",
                    "chips",
                    "follow-up",
                    "quick questions",
                    "recommendations",
                    "shortcuts",
                ],
                "suggested_prompts": [
                    "What are suggested prompts in Copilot?",
                    "How do suggested prompt chips guide my workflow?",
                ],
                "actions": ["open_dashboard"],
                "related_articles": [
                    "ask-a-question",
                    "navigation-actions",
                    "copilot-wrong-topic",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Suggested prompt chips are contextual quick-action buttons displayed in empty conversation states and beneath Copilot responses. Clicking a chip instantly submits a targeted question tailored to your current view.

## Steps
1. Look at the bottom of Copilot's latest message or in the initial empty chat view.
2. Review the suggested prompt chips indicating relevant next inquiries.
3. Click any chip matching your workflow goal (such as "How do I fix low Authority scores?" or "What caused this crawl failure?").
4. Copilot immediately processes the prompt as your next message without requiring manual typing.
5. Examine the generated response, citations, and follow-up options.

## What happens next?
Submitting a suggested prompt bypasses natural language ambiguity. The retrieval engine matches the exact registered prompt template, returning the authoritative help article instantly.

## Important notes
Suggested prompts dynamically adapt based on your active screen: viewing an analysis failure offers diagnostic prompts, while viewing benchmark cluster rankings offers comparative analysis guidance. This ensures relevant guidance is always accessible with one click.""",
        },
        "de": {
            "metadata": {
                "id": "suggested-prompts",
                "version": 1,
                "title": "Verwenden von vorgeschlagenen Folge-Prompt-Chips",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["global", "copilot"],
                "intents": [
                    "vorgeschlagene prompts",
                    "folge-chips",
                    "schnellfrage-chips",
                    "prompt-empfehlungen",
                ],
                "keywords": [
                    "vorgeschlagene prompts",
                    "chips",
                    "nachfragen",
                    "schnellfragen",
                    "vorschläge",
                    "tastenkürzel",
                ],
                "suggested_prompts": [
                    "Was sind vorgeschlagene Prompts im Copilot?",
                    "Wie unterstützen vorgeschlagene Prompt-Chips meinen Arbeitsablauf?",
                ],
                "actions": ["open_dashboard"],
                "related_articles": [
                    "ask-a-question",
                    "navigation-actions",
                    "copilot-wrong-topic",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Vorgeschlagene Prompt-Chips sind kontextbezogene Schnellwahltasten, die in neuen Chats sowie unter Copilot-Antworten erscheinen. Ein Klick darauf sendet sofort eine präzise, auf Ihre aktuelle Ansicht abgestimmte Frage ab.

## Steps
1. Blicken Sie auf den unteren Rand der letzten Antwort oder in das leere Chat-Fenster.
2. Lesen Sie die angebotenen Prompt-Chips durch, die thematisch passende nächste Fragen vorschlagen.
3. Klicken Sie auf einen gewünschten Chip (beispielsweise: „Wie behebe ich niedrige Authority-Werte?“ oder „Warum schlug der Crawl fehl?“).
4. Der Copilot sendet die Frage sofort ab, ohne dass Sie Text von Hand eingeben müssen.
5. Prüfen Sie die gelieferte Auswertung mitsamt Quellennachweisen und neuen Vorschlägen.

## What happens next?
Der Klick auf einen Prompt-Chip umgeht sprachliche Unschärfen. Das System erkennt die hinterlegte Frage exakt und leitet Sie ohne Umwege zum maßgeblichen Hilfeartikel im Handbuch.

## Important notes
Die angezeigten Prompt-Chips passen sich dynamisch an: Bei einer fehlgeschlagenen Analyse erscheinen Diagnose-Prompts, während in Benchmark-Rankings vergleichende Analysefragen bereitgestellt werden. So bleibt die Hilfe jederzeit zielgerichtet.""",
        },
    },
    # 18. pending-actions
    {
        "category": "copilot",
        "en": {
            "metadata": {
                "id": "pending-actions",
                "version": 1,
                "title": "Understanding Copilot Pending Actions",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["project", "copilot"],
                "intents": [
                    "copilot pending actions",
                    "execute action from chat",
                    "action approval flow",
                    "propose analysis run",
                ],
                "keywords": [
                    "pending actions",
                    "confirmation",
                    "start analysis",
                    "update task",
                    "formal report",
                    "proposals",
                ],
                "suggested_prompts": [
                    "What are pending actions in Copilot?",
                    "Which actions can Copilot propose and execute?",
                ],
                "actions": ["open_history", "open_dashboard"],
                "related_articles": [
                    "confirm-or-cancel-action",
                    "copilot-limitations",
                    "active-pipeline-run",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
When you ask Copilot to make changes—such as starting an analysis or updating a recommendation status—it prepares a structured Pending Action card requiring your explicit interactive confirmation before executing.

## Steps
1. Request an operational task in the chat (for example, "Re-run analysis for this project" or "Mark task 5 as done").
2. Copilot verifies prerequisites and generates a Pending Action card in the conversation thread.
3. Review the card details, which specify the exact action type, project ID, and parameter values.
4. Click Confirm to execute the operation, or click Cancel to discard it.
5. Watch the action status indicator update live in the chat card.

## What happens next?
Upon confirmation, the backend API executes the request (such as dispatching a Prefect workflow) and posts a follow-up status update with deep links to track progress.

## Important notes
Permitted pending actions include: starting, re-running, or cancelling analyses; setting project status; updating recommendation task status; and generating formal reports. Destructive operations like project deletion or password resets cannot be proposed as pending actions.""",
        },
        "de": {
            "metadata": {
                "id": "pending-actions",
                "version": 1,
                "title": "Funktionsweise ausstehender Aktionen im Copilot",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["project", "copilot"],
                "intents": [
                    "ausstehende aktionen copilot",
                    "aktion aus chat ausführen",
                    "aktionsfreigabe ablauf",
                    "analyse vorschlagen",
                ],
                "keywords": [
                    "ausstehende aktionen",
                    "bestätigung",
                    "analyse starten",
                    "aufgabe aktualisieren",
                    "formaler bericht",
                    "vorschläge",
                ],
                "suggested_prompts": [
                    "Was sind ausstehende Aktionen im Copilot?",
                    "Welche Aktionen kann der Copilot vorschlagen und ausführen?",
                ],
                "actions": ["open_history", "open_dashboard"],
                "related_articles": [
                    "confirm-or-cancel-action",
                    "copilot-limitations",
                    "active-pipeline-run",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Wenn Sie den Copilot bitten, Änderungen vorzunehmen—wie das Starten einer Analyse oder Aktualisieren einer Empfehlung—erstellt er eine Aktionskarte (Pending Action), die vor der Ausführung Ihre Bestätigung erfordert.

## Steps
1. Formulieren Sie Ihren Arbeitsauftrag im Chat (z. B. „Starte die Analyse für dieses Projekt neu“).
2. Der Copilot prüft die Voraussetzungen und blendet eine Aktionskarte im Chat-Verlauf ein.
3. Kontrollieren Sie die Details der Karte: Aktionstyp, Projekt-ID und betroffene Parameter.
4. Klicken Sie auf Bestätigen, um den Vorgang auszulösen, oder auf Abbrechen, um ihn zu verwerfen.
5. Verfolgen Sie die Live-Aktualisierung des Ausführungsstatus direkt in der Karte.

## What happens next?
Nach der Freigabe führt die Backend-API den Auftrag aus (beispielsweise das Einreihen eines Prefect-Flows) und meldet den Erfolg mit einem Direktlink zur Statusverfolgung im Chat zurück.

## Important notes
Erlaubte Aktionen umfassen: Analysen starten, wiederholen oder abbrechen; Projektstatus ändern; Aufgabenstatus aktualisieren; formale Berichte erzeugen. Destruktive Vorgänge wie das Löschen von Projekten sind prinzipiell ausgeschlossen.""",
        },
    },
    # 19. confirm-or-cancel-action
    {
        "category": "copilot",
        "en": {
            "metadata": {
                "id": "confirm-or-cancel-action",
                "version": 1,
                "title": "Confirming or Cancelling Pending Copilot Actions",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["project", "copilot"],
                "intents": [
                    "confirm copilot action",
                    "cancel pending action",
                    "approve analysis start",
                    "dismiss action proposal",
                ],
                "keywords": [
                    "confirm",
                    "cancel",
                    "pending action",
                    "card",
                    "approval",
                    "execution",
                ],
                "suggested_prompts": [
                    "How do I confirm or cancel an action proposed by Copilot?",
                    "What happens if I cancel a pending action card?",
                ],
                "actions": ["open_history", "open_dashboard"],
                "related_articles": [
                    "pending-actions",
                    "navigation-actions",
                    "active-pipeline-run",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
The two-step confirmation flow protects your projects against accidental changes. You must deliberately click the Confirm button to execute a proposed operation or the Cancel button to discard it.

## Steps
1. Inspect the Pending Action card displayed in your conversation drawer.
2. Verify the action summary, target project name, and proposed status changes.
3. To proceed, click the green Confirm button; the system locks the card and transmits the mutation request to the server.
4. To reject the proposal, click the grey Cancel button; the card marks itself as Cancelled immediately.
5. Review Copilot's follow-up message acknowledging your decision.

## What happens next?
If confirmed, the action executes against the platform API, and the card updates with a completion timestamp and execution link. If cancelled, no database records are modified, and the pending token is invalidated.

## Important notes
Once confirmed and dispatched to the backend, actions cannot be reversed through the chat card. For example, if a pipeline run is started, cancelling it requires using the standard pipeline cancellation control in Analysis History.""",
        },
        "de": {
            "metadata": {
                "id": "confirm-or-cancel-action",
                "version": 1,
                "title": "Bestätigen oder Abbrechen ausstehender Copilot-Aktionen",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["project", "copilot"],
                "intents": [
                    "copilot-aktion bestätigen",
                    "ausstehende aktion abbrechen",
                    "analysestart freigeben",
                    "aktionsvorschlag verwerfen",
                ],
                "keywords": [
                    "bestätigen",
                    "abbrechen",
                    "aktionskarte",
                    "freigabe",
                    "ausführung",
                    "sicherheit",
                ],
                "suggested_prompts": [
                    "Wie bestätige oder verwerfe ich eine vom Copilot vorgeschlagene Aktion?",
                    "Was geschieht, wenn ich eine Aktionskarte abbreche?",
                ],
                "actions": ["open_history", "open_dashboard"],
                "related_articles": [
                    "pending-actions",
                    "navigation-actions",
                    "active-pipeline-run",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Der Zwei-Stufen-Bestätigungsdialog schützt Ihre Projekte vor unbeabsichtigten Änderungen. Sie müssen ausdrücklich auf Bestätigen klicken, um die Aktion auszuführen, oder auf Abbrechen, um sie zu verwerfen.

## Steps
1. Prüfen Sie die Aktionskarte in der Copilot-Seitenleiste aufmerksam.
2. Kontrollieren Sie die Zusammenfassung, den Zielprojektnamen und die vorgeschlagenen Werte.
3. Zur Freigabe klicken Sie auf Bestätigen; das System sperrt die Karte und sendet den Auftrag an den Server.
4. Zur Ablehnung klicken Sie auf Abbrechen; die Karte wird sofort als Abgebrochen markiert.
5. Lesen Sie die Rückmeldung des Copilot zur Bestätigung oder Stornierung.

## What happens next?
Wurde die Aktion bestätigt, führt die API den Befehl aus und die Karte zeigt den Abschlussstatus mitsamt Link an. Bei einem Abbruch werden keinerlei Daten verändert und der Freigabe-Token verfällt.

## Important notes
Einmal bestätigte und an das Backend übergebene Aufträge können nicht über die Chatkarte rückgängig gemacht werden. Ein gestarteter Pipeline-Lauf muss bei Bedarf im Analyse-Verlauf regulär abgebrochen werden.""",
        },
    },
    # 20. copilot-conversation-history
    {
        "category": "copilot",
        "en": {
            "metadata": {
                "id": "copilot-conversation-history",
                "version": 1,
                "title": "Managing Copilot Conversation History",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["global", "copilot"],
                "intents": [
                    "conversation history",
                    "view past chats",
                    "resume copilot session",
                    "chat history list",
                ],
                "keywords": [
                    "history",
                    "conversations",
                    "sessions",
                    "threads",
                    "resume chat",
                    "persistence",
                ],
                "suggested_prompts": [
                    "Where can I find my past Copilot conversation sessions?",
                    "How do I resume an earlier discussion with Copilot?",
                ],
                "actions": ["open_dashboard"],
                "related_articles": [
                    "delete-conversation",
                    "copilot-data-retention",
                    "global-and-project-copilot",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Copilot stores past conversation threads, allowing you to review previous explanations, revisit citations, and resume earlier discussions. Histories are organized chronologically and scoped to your active workspace mode.

## Steps
1. Open the Copilot drawer by clicking the chat icon in the header.
2. Click the History icon (clock symbol) located in the Copilot top bar.
3. Browse the chronological list of previous conversation sessions.
4. Click on any past conversation title to reload its messages, action cards, and citations into the drawer view.
5. Continue the discussion by typing a new message, or click the New Chat button to start a fresh thread.

## What happens next?
Selecting a session retrieves the entire message thread from the database and restores the complete interactive context, enabling seamless follow-up inquiries.

## Important notes
Project-scoped conversations remain strictly isolated to the project in which they occurred. When in Global Mode, the history displays cross-project sessions. All conversations are preserved until manually deleted or cleaned up by retention policies.""",
        },
        "de": {
            "metadata": {
                "id": "copilot-conversation-history",
                "version": 1,
                "title": "Verwalten des Copilot-Konversationsverlaufs",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["global", "copilot"],
                "intents": [
                    "konversationsverlauf",
                    "frühere chats anzeigen",
                    "copilot-sitzung fortsetzen",
                    "chat-verlaufsliste",
                ],
                "keywords": [
                    "verlauf",
                    "konversationen",
                    "sitzungen",
                    "threads",
                    "chat fortsetzen",
                    "persistenz",
                ],
                "suggested_prompts": [
                    "Wo finde ich meine früheren Copilot-Konversationen?",
                    "Wie setze ich eine frühere Diskussion mit dem Copilot fort?",
                ],
                "actions": ["open_dashboard"],
                "related_articles": [
                    "delete-conversation",
                    "copilot-data-retention",
                    "global-and-project-copilot",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Der Copilot speichert vergangene Konversationen dauerhaft, sodass Sie frühere Erklärungen, Zitate und Empfehlungen jederzeit einsehen oder fortführen können. Verläufe sind chronologisch sortiert und kontextbezogen gegliedert.

## Steps
1. Öffnen Sie die Copilot-Seitenleiste über das Chat-Symbol in der Kopfzeile.
2. Klicken Sie auf das Verlaufssymbol (Uhr) in der oberen Leiste des Copilot-Fensters.
3. Durchstöbern Sie die chronologische Liste früherer Chatsitzungen.
4. Klicken Sie auf einen Eintrag, um alle Nachrichten, Aktionskarten und Zitate wiederherzustellen.
5. Setzen Sie den Dialog mit einer neuen Frage fort oder klicken Sie auf Neuer Chat für einen leeren Verlauf.

## What happens next?
Beim Auswählen eines Eintrags lädt das System den gesamten Nachrichtenverlauf aus der Datenbank und stellt den interaktiven Kontext nahtlos im Chatfenster wieder her.

## Important notes
Projektbezogene Konversationen bleiben strikt dem jeweiligen Projekt zugeordnet. Im globalen Modus sehen Sie übergeordnete Chatsitzungen. Alle Konversationen bleiben erhalten, bis sie manuell gelöscht oder über Aufbewahrungsregeln bereinigt werden.""",
        },
    },
    # 21. delete-conversation
    {
        "category": "copilot",
        "en": {
            "metadata": {
                "id": "delete-conversation",
                "version": 1,
                "title": "Deleting Copilot Conversations and Clearing History",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["global", "copilot"],
                "intents": [
                    "delete copilot conversation",
                    "clear chat history",
                    "remove conversation thread",
                    "erase copilot messages",
                ],
                "keywords": [
                    "delete chat",
                    "clear history",
                    "erase conversation",
                    "remove session",
                    "privacy",
                ],
                "suggested_prompts": [
                    "How do I delete a conversation thread in Copilot?",
                    "Does deleting a chat undo actions I confirmed in it?",
                ],
                "actions": ["open_dashboard"],
                "related_articles": [
                    "copilot-conversation-history",
                    "copilot-data-retention",
                    "copilot-limitations",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
You can permanently delete individual Copilot conversation sessions from the history sidebar to maintain a clean workspace and remove stored chat records from the database.

## Steps
1. Open the Copilot drawer and click the History icon in the top header.
2. Locate and hover over the conversation thread you want to remove.
3. Click the red trash can (Delete) icon on the right side of the session item.
4. Review the confirmation modal warning that this deletion is immediate and irreversible.
5. Click Delete to confirm the removal.
6. The conversation disappears immediately from your list, and the active chat area resets.

## What happens next?
The conversation record, all associated chat messages, and resolved pending action metadata are purged permanently from the platform database.

## Important notes
Deleting a conversation does not reverse operations that were previously confirmed and executed (such as pipeline runs, status updates, or generated reports). Project audit data, score records, and formal reports remain completely unaffected.""",
        },
        "de": {
            "metadata": {
                "id": "delete-conversation",
                "version": 1,
                "title": "Löschen von Copilot-Konversationen und Bereinigen des Verlaufs",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["global", "copilot"],
                "intents": [
                    "copilot-konversation löschen",
                    "chat-verlauf leeren",
                    "nachrichten-thread entfernen",
                    "copilot-nachrichten löschen",
                ],
                "keywords": [
                    "chat löschen",
                    "verlauf leeren",
                    "konversation entfernen",
                    "sitzung löschen",
                    "datenschutz",
                ],
                "suggested_prompts": [
                    "Wie lösche ich einen Konversationsverlauf im Copilot?",
                    "Macht das Löschen eines Chats zuvor bestätigte Aktionen rückgängig?",
                ],
                "actions": ["open_dashboard"],
                "related_articles": [
                    "copilot-conversation-history",
                    "copilot-data-retention",
                    "copilot-limitations",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Sie können einzelne Copilot-Konversationen jederzeit dauerhaft aus der Verlaufsleiste löschen, um Übersichtlichkeit zu wahren und gespeicherte Chat-Nachrichten vollständig aus der Datenbank zu entfernen.

## Steps
1. Öffnen Sie die Copilot-Seitenleiste und klicken Sie auf das Verlaufssymbol in der oberen Leiste.
2. Bewegen Sie den Mauszeiger über den Konversationseintrag, den Sie entfernen möchten.
3. Klicken Sie auf das rote Papierkorbsymbol (Löschen) am rechten Rand des Eintrags.
4. Lesen Sie den Bestätigungsdialog, der darauf hinweist, dass dieser Schritt unwiderruflich ist.
5. Bestätigen Sie den Vorgang mit einem Klick auf Löschen.
6. Der Eintrag wird sofort entfernt und das aktive Chatfenster wird in den Anfangszustand zurückgesetzt.

## What happens next?
Der Konversationsdatensatz, sämtliche zugehörigen Nachrichten und Metadaten zu Aktionen werden unwiderruflich aus der Datenbank gelöscht.

## Important notes
Das Löschen einer Konversation macht bereits bestätigte und ausgeführte Aktionen (wie gestartete Pipeline-Läufe oder geänderte Aufgaben) nicht rückgängig. Projektergebnisse, Noten und Berichte bleiben vollkommen unberührt.""",
        },
    },
    # 22. copilot-data-retention
    {
        "category": "copilot",
        "en": {
            "metadata": {
                "id": "copilot-data-retention",
                "version": 1,
                "title": "Copilot Data Retention and Privacy Policies",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["global", "copilot"],
                "intents": [
                    "copilot data retention",
                    "copilot privacy policy",
                    "how long are chats stored",
                    "automatic chat cleanup",
                ],
                "keywords": [
                    "retention",
                    "privacy",
                    "cleanup",
                    "data lifecycle",
                    "security",
                    "single-admin",
                ],
                "suggested_prompts": [
                    "How long are Copilot conversations retained in the database?",
                    "Is my conversation data shared with third-party models?",
                ],
                "actions": ["open_dashboard", "open_account"],
                "related_articles": [
                    "copilot-conversation-history",
                    "delete-conversation",
                    "admin-safety",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Copilot conversation data is governed by automated retention policies. Background cleanup flows periodically purge aged chat sessions while preserving essential project audit metrics, findings, and formal reports.

## Steps
1. Review your installation's data retention settings under Account or Admin documentation.
2. Routine conversations are stored locally in the database during active project auditing periods.
3. Automated Prefect retention flows periodically identify and purge expired conversation sessions based on configured limits.
4. If you wish to delete sensitive discussions immediately, use the manual delete button in Conversation History.
5. Confirm that project scorecards, criteria quotes, and formal reports remain preserved after cleanup.

## What happens next?
When the retention period elapses, background jobs delete old Copilot messages and action tokens without interrupting active platform users or ongoing pipeline audits.

## Important notes
Copilot queries and chat sessions are stored exclusively within your secure deployment instance. Prompts are never used to train external public foundation models or shared with unauthorized third parties, respecting academic and enterprise privacy standards.""",
        },
        "de": {
            "metadata": {
                "id": "copilot-data-retention",
                "version": 1,
                "title": "Datenaufbewahrung und Datenschutz beim Copilot",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["global", "copilot"],
                "intents": [
                    "copilot datenaufbewahrung",
                    "copilot datenschutz",
                    "wie lange werden chats gespeichert",
                    "automatische chatbereinigung",
                ],
                "keywords": [
                    "aufbewahrung",
                    "datenschutz",
                    "bereinigung",
                    "lebenszyklus",
                    "sicherheit",
                    "single-admin",
                ],
                "suggested_prompts": [
                    "Wie lange bleiben Copilot-Konversationen in der Datenbank gespeichert?",
                    "Werden meine Chatdaten zum Training externer KI-Modelle verwendet?",
                ],
                "actions": ["open_dashboard", "open_account"],
                "related_articles": [
                    "copilot-conversation-history",
                    "delete-conversation",
                    "admin-safety",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Konversationsdaten des Copilot unterliegen automatisierten betrieblichen Aufbewahrungsregeln. Geplante Hintergrundprozesse bereinigen veraltete Chatsitzungen in regelmäßigen Intervallen, während alle Audit-Daten, berechnete Kriteriennoten, Belege und Berichte dauerhaft und unveränderlich erhalten bleiben.

## Steps
1. Prüfen Sie die Aufbewahrungsrichtlinien Ihrer Organisation in der Kontoverwaltung oder Systemdokumentation.
2. Laufende Chats werden während aktiver Projektphasen lokal in der Datenbank vorgehalten und dem jeweiligen Arbeitskontext zugeordnet.
3. Automatisierte Prefect-Bereinigungs-Flows identifizieren und löschen abgelaufene Konversationen anhand konfigurierter Aufbewahrungsfristen.
4. Zur sofortigen und rückstandsfreien Entfernung vertraulicher Fragen nutzen Sie die manuelle Löschfunktion im Konversationsverlauf.
5. Vergewissern Sie sich, dass Projekt-Scorecards, Textbelege und formale Berichte bei der Bereinigung vollständig unberührt bleiben.

## What happens next?
Nach Ablauf der definierten Aufbewahrungsfrist entfernen Hintergrundjobs veraltete Copilot-Nachrichten und Aktions-Tokens vollständig und ohne jegliche Beeinträchtigung des laufenden Analysebetriebs.

## Important notes
Copilot-Anfragen verbleiben sicher innerhalb Ihrer eigenen Serverinstanz. Eingaben werden niemals zum Training öffentlicher Basismodelle herangezogen oder an unbefugte Dritte weitergegeben, um universitären Datenschutzstandards vollauf zu genügen.""",
        },
    },
    # 23. copilot-limitations
    {
        "category": "copilot",
        "en": {
            "metadata": {
                "id": "copilot-limitations",
                "version": 1,
                "title": "Copilot Safety Guardrails and Prohibited Operations",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["global", "copilot"],
                "intents": [
                    "copilot limitations",
                    "what copilot cannot do",
                    "prohibited copilot actions",
                    "copilot security boundaries",
                ],
                "keywords": [
                    "limitations",
                    "guardrails",
                    "prohibited",
                    "security boundaries",
                    "safety",
                    "forbidden actions",
                ],
                "suggested_prompts": [
                    "What actions is Copilot prohibited from performing?",
                    "Can Copilot delete a project or reset passwords?",
                ],
                "actions": ["open_account", "open_dashboard"],
                "related_articles": [
                    "pending-actions",
                    "copilot-overview",
                    "permission-problem",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Copilot operates under strict safety guardrails. It cannot delete projects, change passwords, expose API secrets or environment variables, modify crawler limits directly, or access projects outside your deployment.

## Steps
1. Request an action via Copilot.
2. If the request involves a permitted workflow (such as starting a run or updating a task), Copilot drafts a Pending Action card.
3. If you ask Copilot to delete a project, it politely declines and directs you to Project Settings.
4. If you ask Copilot to change administrator credentials, it instructs you to visit Account Profile.
5. If you ask Copilot to expose system secrets or environment tokens, it refuses on security grounds.

## What happens next?
When a prohibited action is requested, Copilot intercepts the request before dispatching any API calls, providing clear guidance on how to perform the operation manually if authorized.

## Important notes
These restrictions are enforced at the API layer, meaning prompt injection or creative phrasing cannot bypass them. Destructive operations always require direct administrative interaction on dedicated platform screens.""",
        },
        "de": {
            "metadata": {
                "id": "copilot-limitations",
                "version": 1,
                "title": "Sicherheitsgrenzen und unzulässige Aktionen des Copilot",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["global", "copilot"],
                "intents": [
                    "copilot einschränkungen",
                    "was copilot nicht kann",
                    "verbotene copilot aktionen",
                    "copilot sicherheitsgrenzen",
                ],
                "keywords": [
                    "einschränkungen",
                    "sicherheitsgrenzen",
                    "unzulässig",
                    "schutzregeln",
                    "sicherheit",
                    "verbotene aktionen",
                ],
                "suggested_prompts": [
                    "Welche Aktionen darf der Copilot keinesfalls ausführen?",
                    "Kann der Copilot ein Projekt löschen oder Passwörter zurücksetzen?",
                ],
                "actions": ["open_account", "open_dashboard"],
                "related_articles": [
                    "pending-actions",
                    "copilot-overview",
                    "permission-problem",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Der Copilot unterliegt strengen Sicherheitsgrenzen: Er kann niemals Projekte löschen, Passwörter ändern, API-Schlüssel oder Umgebungsvariablen preisgeben, Crawler-Limits direkt manipulieren oder externe Systeme abfragen.

## Steps
1. Bitten Sie den Copilot um die Durchführung einer bestimmten Systemaufgabe.
2. Handelt es sich um eine erlaubte Aktion (z. B. Analysestart), erstellt er eine bestätigungspflichtige Aktionskarte.
3. Fordern Sie die Löschung eines Projekts an, lehnt der Copilot ab und verweist auf die Projekteinstellungen.
4. Bitten Sie um die Änderung des Passworts, führt der Copilot zur Kontoverwaltung.
5. Versuchen Sie, System-Tokens oder Geheimnisse abzufragen, verweigert der Copilot die Antwort aus Sicherheitsgründen.

## What happens next?
Wird eine unzulässige Aktion angefordert, blockiert das System den Befehl vor dem Absenden an die API und erklärt verständlich, wie Sie die Änderung manuell auf der entsprechenden Seite durchführen können.

## Important notes
Diese Einschränkungen sind fest in der API verankert und können auch durch Prompt-Injection nicht umgangen werden. Destruktive Aktionen erfordern stets die persönliche Ausführung durch den Administrator auf den vorgesehenen Masken.""",
        },
    },
    # 24. copilot-language-support
    {
        "category": "copilot",
        "en": {
            "metadata": {
                "id": "copilot-language-support",
                "version": 1,
                "title": "Bilingual Language Support in GEOlyse Copilot",
                "locale": "en",
                "visibility": "authenticated",
                "contexts": ["global", "copilot"],
                "intents": [
                    "copilot language support",
                    "use copilot in german",
                    "switch copilot language",
                    "bilingual ai assistant",
                ],
                "keywords": [
                    "language",
                    "german",
                    "english",
                    "bilingual",
                    "localization",
                    "translations",
                ],
                "suggested_prompts": [
                    "Can I use Copilot in both German and English?",
                    "How does Copilot decide which language to respond in?",
                ],
                "actions": ["open_dashboard"],
                "related_articles": [
                    "copilot-overview",
                    "ask-a-question",
                    "sources-and-citations",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
GEOlyse Copilot provides full native support for English and German. It automatically delivers responses, citations, suggested prompt chips, and action labels in the language matching your active user interface preference.

## Steps
1. Click the language switcher icon in the main platform header to toggle between English and German.
2. Open the Copilot drawer by clicking the chat toggle button.
3. Notice that suggested prompt chips, header titles, and empty state cards immediately display in your chosen language.
4. Ask a question in your preferred language regarding platform features or audit results.
5. Review the localized response, which references canonical documentation articles authored specifically in that language.

## What happens next?
The retrieval pipeline scopes documentation searches to the matching locale directory, ensuring cited help articles and terminology align perfectly with the on-screen user interface.

## Important notes
If you submit a German prompt while the UI is set to English, Copilot intelligently answers in German while referencing relevant documentation. For full consistency with button labels and menu names, keep your prompt language aligned with your interface language.""",
        },
        "de": {
            "metadata": {
                "id": "copilot-language-support",
                "version": 1,
                "title": "Zweisprachige Unterstützung im GEOlyse-Copilot",
                "locale": "de",
                "visibility": "authenticated",
                "contexts": ["global", "copilot"],
                "intents": [
                    "copilot sprachunterstützung",
                    "copilot auf deutsch nutzen",
                    "copilot sprache wechseln",
                    "zweisprachiger ki assistent",
                ],
                "keywords": [
                    "sprache",
                    "deutsch",
                    "englisch",
                    "zweisprachig",
                    "lokalisierung",
                    "übersetzungen",
                ],
                "suggested_prompts": [
                    "Kann ich den Copilot auf Deutsch und Englisch nutzen?",
                    "Wie entscheidet der Copilot, in welcher Sprache er antwortet?",
                ],
                "actions": ["open_dashboard"],
                "related_articles": [
                    "copilot-overview",
                    "ask-a-question",
                    "sources-and-citations",
                ],
                "last_reviewed": "2026-09-05",
            },
            "body": """## Short answer
Der GEOlyse-Copilot unterstützt Deutsch und Englisch vollständig, intuitiv und nativ. Sämtliche Antworten, Quellenzitate, Prompt-Chips und Aktionsbeschriftungen werden automatisch an Ihre gewählte Spracheinstellung im System angepasst.

## Steps
1. Klicken Sie auf den Sprachwechsler in der Kopfzeile, um jederzeit zwischen Deutsch und Englisch umzuschalten.
2. Öffnen Sie die Copilot-Seitenleiste über das Chat-Symbol in der oberen Leiste.
3. Beachten Sie, dass vorgeschlagene Prompt-Chips, Titel und Hilfetexte sofort in der ausgewählten Sprache erscheinen.
4. Formulieren Sie Ihre Frage in Ihrer bevorzugten Sprache bezüglich Plattformfunktionen oder konkreten Auditergebnissen.
5. Prüfen Sie die lokalisierte Antwort, deren Quellennachweise auf speziell in dieser Sprache verfasste Hilfeartikel verweisen.

## What happens next?
Die Such-Engine grenzt die Dokumentensuche auf den entsprechenden Sprachordner ein. Dies stellt sicher, dass zitierte Artikel, Glossarbegriffe und Kriterienbezeichnungen exakt mit den Oberflächentexten und Buttons übereinstimmen.

## Important notes
Stellen Sie eine deutsche Frage bei englischer Benutzeroberfläche, antwortet der Copilot intelligent auf Deutsch unter Einbindung passender Dokumente. Für maximale begriffliche Übereinstimmung mit Bildschirmmenüs empfiehlt sich die Abstimmung von Frage- und Anzeigesprache.""",
        },
    },
]
