from __future__ import annotations

RECS_DE = [
    {
        "id": "recommendations-overview",
        "category": "recommendations",
        "metadata": {
            "id": "recommendations-overview",
            "version": 1,
            "title": "Übersicht über Aufgaben und Empfehlungen",
            "locale": "de",
            "visibility": "authenticated",
            "contexts": ["recommendations", "tasks", "projects"],
            "intents": [
                "empfehlungen anzeigen",
                "was sind aufgaben und empfehlungen",
                "wie nutze ich den aufgabenbereich",
                "empfehlungen abarbeiten",
            ],
            "keywords": [
                "empfehlungen",
                "aufgaben",
                "handlungsbedarf",
                "optimierung",
                "lösungsquote",
                "prioritäten",
            ],
            "suggested_prompts": [
                "Was sind Empfehlungen in GEOlyse?",
                "Wie navigiere ich im Aufgabenbereich?",
                "Wo finde ich Quick Wins für mein Projekt?",
            ],
            "actions": ["open_recommendations", "open_tasks"],
            "related_articles": ["recommendation-priority", "recommendation-status", "sorting-and-filtering"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Der Aufgaben- und Empfehlungsbereich liefert eine priorisierte Liste konkreter Maßnahmen, die während der LLM-Evaluation ermittelt wurden, gegliedert nach betroffenen URLs, Dringlichkeit und kanonischen Kriterien zur gezielten Steigerung Ihrer KI-Sichtbarkeit.

## Steps

1. Wählen Sie Ihr Projekt aus und klicken Sie in der Seitenleiste auf **Empfehlungen**.
2. Prüfen Sie die Kennzahlenleiste: erfasste Seiten, Seiten mit Handlungsbedarf, offene Empfehlungen und die aktuelle Lösungsquote.
3. Wechseln Sie zwischen den Reitern: **Alle Seiten**, **Quick Wins & Hohe Priorität**, **Handlungsbedarf**, **Überprüfung ausstehend** und **Erledigte Aufgaben**.
4. Öffnen Sie ein URL-Akkordeon, um spezifische Mängel, Begründungen und Textvorschläge einzusehen.
5. Nutzen Sie den **AI-Lösungsassistenten**, um konkrete Formulierungshilfen und Quellcode-Auszüge für Ihr Redaktionssystem abzurufen.

## What happens next?

Die schrittweise Behebung der aufgeführten Punkte beseitigt strukturelle und inhaltliche Schwachstellen und führt bei der nächsten Analyse zu höheren Kriterienwerten.

## Important notes

- Jede Empfehlung verweist direkt auf die konkrete Webseite oder das PDF-Dokument, an dem der Mangel festgestellt wurde.
- Die Umsetzung von Empfehlungen wirkt sich direkt auf den GEO-Score aus; Aufgaben hoher Priorität bringen den größten Punktezuwachs.
- Abgeschlossene und verworfene Aufgaben werden im Archiv erfasst, sodass Ihr Verlauf vollständig nachvollziehbar bleibt.""",
    },
    {
        "id": "recommendation-priority",
        "category": "recommendations",
        "metadata": {
            "id": "recommendation-priority",
            "version": 1,
            "title": "Prioritätsstufen von Empfehlungen verstehen",
            "locale": "de",
            "visibility": "authenticated",
            "contexts": ["recommendations", "tasks", "projects"],
            "intents": [
                "prioritätsstufen von empfehlungen",
                "was zuerst bearbeiten",
                "hohe mittlere niedrige priorität",
                "aufgaben priorisieren",
            ],
            "keywords": [
                "priorität",
                "hohe priorität",
                "mittlere priorität",
                "niedrige priorität",
                "triage",
                "punkteeinfluss",
            ],
            "suggested_prompts": [
                "Wie legt GEOlyse die Priorität von Aufgaben fest?",
                "Was macht eine Empfehlung hochprioritär?",
                "Sollte ich alle Aufgaben mit hoher Priorität zuerst lösen?",
            ],
            "actions": ["open_recommendations"],
            "related_articles": ["recommendations-overview", "mark-task-done", "low-score"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

GEOlyse stuft Empfehlungen in die Prioritätsstufen Hoch, Mittel und Niedrig ein, basierend auf deren Gewichtung innerhalb des GEO-Scores und ihrem Potenzial, Zitate in generativen KI-Suchmaschinen zu ermöglichen oder zu blockieren.

## Steps

1. Rufen Sie den Bereich **Empfehlungen** innerhalb Ihres Projekts auf.
2. Beachten Sie die farbigen Prioritätsabzeichen: Rot für **Hoch**, Gelb für **Mittel** und Blau für **Niedrig**.
3. Filtern Sie nach **Hohe Priorität**, um kritische Hindernisse wie unlesbare PDF-Texte, fehlende Fristen oder fehlende Zitationssignale sofort anzugehen.
4. Bearbeiten Sie Aufgaben mit **Mittlerer Priorität**, um Lesbarkeit, Zwischenüberschriften und Modulbeschreibungen zu verbessern.
5. Planen Sie Aufgaben mit **Niedriger Priorität** für reguläre redaktionelle Pflegemaßnahmen wie Metadaten-Feinschliff ein.

## What happens next?

Die Konzentration auf hochprioritäre Aufgaben behebt rasch die stärksten Punktabzüge und führt Ihr Projekt am schnellsten aus dem Bereich mit Handlungsbedarf heraus.

## Important notes

- Aufgaben mit hoher Priorität markieren wesentliche Extraktions- oder Nachweisdefizite, die KI-Modelle am Zitieren Ihrer Inhalte hindern.
- Auch mittlere und niedrige Aufgaben stärken die langfristige institutionelle Autorität und sollten systematisch abgearbeitet werden.
- Prioritäten werden in Stufe 5 der Pipeline deterministisch anhand von Kriteriengewichten und Seitenbedeutung ermittelt.""",
    },
    {
        "id": "recommendation-status",
        "category": "recommendations",
        "metadata": {
            "id": "recommendation-status",
            "version": 1,
            "title": "Lebenszyklus und Status von Empfehlungen",
            "locale": "de",
            "visibility": "authenticated",
            "contexts": ["recommendations", "tasks", "projects"],
            "intents": [
                "status von empfehlungen",
                "lebenszyklus von aufgaben",
                "unterschied erledigt und verworfen",
                "empfehlungsstatus verwalten",
            ],
            "keywords": [
                "status",
                "offen",
                "erledigt",
                "verworfen",
                "lebenszyklus",
                "workflow",
            ],
            "suggested_prompts": [
                "Was unterscheidet 'Als erledigt markieren' von 'Verwerfen'?",
                "Welche Statuswerte gibt es für Empfehlungen?",
                "Wo finde ich erledigte oder verworfene Aufgaben?",
            ],
            "actions": ["open_recommendations", "open_tasks"],
            "related_articles": ["mark-task-done", "dismiss-task", "reopen-task"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Jede Empfehlung durchläuft drei Statuszustände: **Offen** (aktiver Handlungsbedarf), **Erledigt** (nach Anpassung im CMS als gelöst markiert) und **Verworfen** (begründet als unzutreffend oder nicht umsetzbar abgelehnt).

## Steps

1. Prüfen Sie im Aufgabenbereich den aktuellen Status jedes Eintrags.
2. Bearbeiten Sie **offene** Aufgaben, indem Sie die Optimierungen in Ihrem Redaktionssystem (CMS) vornehmen.
3. Klicken Sie auf **Als erledigt markieren**, sobald Sie die Anpassungen im Quelltext oder CMS veröffentlicht haben.
4. Wählen Sie **Verwerfen**, wenn eine Empfehlung redaktionellen Vorgaben oder institutionellen Rahmenbedingungen widerspricht.
5. Rufen Sie den Reiter **Erledigte Aufgaben** auf, um alle abgeschlossenen oder verworfenen Einträge einzusehen.

## What happens next?

Das Markieren als erledigt aktualisiert unmittelbar Ihre Lösungsquote und verschiebt die Einträge ins Archiv, wodurch die Arbeitsliste übersichtlich bleibt.

## Important notes

- Das Setzen auf „Erledigt“ dokumentiert den Arbeitsfortschritt im Team; der GEO-Score aktualisiert sich jedoch erst nach einer Folgeanalyse.
- Das Verwerfen erfordert eine Bestätigung im Dialogfenster, um versehentliches Ausblenden wichtiger Optimierungen zu verhindern.
- Sowohl erledigte als auch verworfene Aufgaben können im Archiv jederzeit wieder in den Status „Offen“ versetzt werden.""",
    },
    {
        "id": "mark-task-done",
        "category": "recommendations",
        "metadata": {
            "id": "mark-task-done",
            "version": 1,
            "title": "Aufgaben als erledigt markieren",
            "locale": "de",
            "visibility": "authenticated",
            "contexts": ["recommendations", "tasks", "projects"],
            "intents": [
                "aufgabe als erledigt markieren",
                "empfehlung abschließen",
                "status auf gelöst setzen",
                "lösungsfortschritt erfassen",
            ],
            "keywords": [
                "erledigt markieren",
                "abgeschlossen",
                "lösungsquote",
                "fortschritt",
                "aufgaben archiv",
                "bearbeitungsstand",
            ],
            "suggested_prompts": [
                "Wie markiere ich eine Empfehlung als erledigt?",
                "Wie verändert sich die Lösungsquote beim Erledigen?",
                "Aktualisiert das Erledigen sofort meinen Punktestand?",
            ],
            "actions": ["open_recommendations"],
            "related_articles": ["recommendation-status", "reopen-task", "reanalyze-after-fix"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Das Markieren einer Empfehlung als erledigt dokumentiert, dass Sie die inhaltliche oder strukturelle Änderung im CMS publiziert haben, erhöht sofort Ihre Lösungsquote und verschiebt die Aufgabe ins Archiv.

## Steps

1. Öffnen Sie die Ansicht **Empfehlungen** in Ihrem Projekt.
2. Klappen Sie den betroffenen URL-Abschnitt auf und suchen Sie die gewünschte Aufgabe.
3. Stellen Sie sicher, dass die geforderten Daten (z. B. Fristen, Schema-Daten oder Modultexte) auf der Live-Webseite veröffentlicht sind.
4. Klicken Sie auf die Schaltfläche **Als erledigt markieren** (Häkchen-Symbol) auf der rechten Seite der Empfehlungskarte.
5. Verfolgen Sie den sofortigen Anstieg der prozentualen **Lösungsquote** in der oberen Kennzahlenleiste.

## What happens next?

Die Empfehlung wechselt von „Offen“ zu „Erledigt“ und wird in den Reiter **Erledigte Aufgaben** verschoben. Eine Erfolgsmeldung bestätigt die Aktion.

## Important notes

- Das Markieren als erledigt ist ein Workflow-Schritt im Interface und startet nicht automatisch einen Web-Crawl.
- Um den Erfolg technisch zu verifizieren und den GEO-Score anzuheben, starten Sie eine Seitenanalyse oder einen Gesamtlauf.
- Stellt eine Folgeanalyse fest, dass das Problem weiterhin besteht, wird die Aufgabe erneut zur Prüfung vorgelegt.""",
    },
    {
        "id": "dismiss-task",
        "category": "recommendations",
        "metadata": {
            "id": "dismiss-task",
            "version": 1,
            "title": "Nicht zutreffende Empfehlungen verwerfen",
            "locale": "de",
            "visibility": "authenticated",
            "contexts": ["recommendations", "tasks", "projects"],
            "intents": [
                "empfehlung verwerfen",
                "aufgabe ignorieren",
                "empfehlung ausblenden",
                "unpassenden vorschlag ablehnen",
            ],
            "keywords": [
                "verwerfen",
                "ignorieren",
                "ausblenden",
                "unzutreffend",
                "archiv",
                "arbeitsliste bereinigen",
            ],
            "suggested_prompts": [
                "Wann sollte ich eine Empfehlung verwerfen?",
                "Wie entferne ich Empfehlungen, ohne sie umzusetzen?",
                "Kann ich verworfene Empfehlungen später wiederherstellen?",
            ],
            "actions": ["open_recommendations"],
            "related_articles": ["recommendation-status", "reopen-task", "recommendations-overview"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Das Verwerfen einer Empfehlung ermöglicht es Ihnen, nicht zutreffende oder bewusst abgelehnte Vorschläge aus der aktiven Liste zu entfernen, während sie zur Nachvollziehbarkeit im Archiv erhalten bleiben.

## Steps

1. Öffnen Sie den Bereich **Empfehlungen** in Ihrem Projekt.
2. Steuern Sie die Empfehlung an, die Sie nicht umsetzen möchten.
3. Klicken Sie auf die Schaltfläche **Verwerfen** (Durchgestrichener Kreis) auf der Aufgabenkarte.
4. Lesen Sie den Hinweistext im Bestätigungsdialog, der erläutert, dass die Aufgabe jederzeit reaktiviert werden kann.
5. Bestätigen Sie den Vorgang mit einem Klick auf **Empfehlung verwerfen**.

## What happens next?

Die Aufgabe erhält den Status „Verworfen“, verschwindet aus der aktiven Übersicht und wird im Reiter **Erledigte Aufgaben** einsortiert.

## Important notes

- Das Verwerfen verhindert eine unübersichtliche Aufgabenliste, wenn KI-Vorschläge nicht zu den Vorgaben der Universität passen.
- Verworfene Aufgaben zählen nicht als gelöst für den GEO-Score; bestehende Defizite fließen weiterhin in die Kriterienbewertung ein.
- Sollte sich die redaktionelle Einschätzung ändern, lässt sich jeder verworfene Eintrag über die Reaktivieren-Schaltfläche zurückholen.""",
    },
    {
        "id": "reopen-task",
        "category": "recommendations",
        "metadata": {
            "id": "reopen-task",
            "version": 1,
            "title": "Erledigte oder verworfene Aufgaben wieder öffnen",
            "locale": "de",
            "visibility": "authenticated",
            "contexts": ["recommendations", "tasks", "projects"],
            "intents": [
                "aufgabe wieder öffnen",
                "verworfene empfehlung reaktivieren",
                "archivierte aufgabe wiederherstellen",
                "status zurücksetzen auf offen",
            ],
            "keywords": [
                "wieder öffnen",
                "reaktivieren",
                "wiederherstellen",
                "archiv",
                "aufgabenstatus",
                "offene aufgaben",
            ],
            "suggested_prompts": [
                "Wie öffne ich eine versehentlich erledigte Aufgabe wieder?",
                "Wo finde ich verworfene Empfehlungen zur Reaktivierung?",
                "Was passiert mit der Lösungsquote beim Wiedereröffnen?",
            ],
            "actions": ["open_recommendations"],
            "related_articles": ["mark-task-done", "dismiss-task", "recommendation-status"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Sie können jede erledigte oder verworfene Empfehlung jederzeit reaktivieren, indem Sie im Reiter für erledigte Aufgaben die Option „Wieder öffnen“ wählen, wodurch der Eintrag in die aktive Arbeitsliste zurückkehrt.

## Steps

1. Wechseln Sie in Ihrem Projekt in den Bereich **Empfehlungen**.
2. Klicken Sie am oberen Rand der Liste auf den Reiter **Erledigte Aufgaben**.
3. Suchen Sie nach der gewünschten Aufgabe mithilfe des Suchfelds oder der URL-Filter.
4. Klicken Sie auf die Schaltfläche **Wieder öffnen** (Pfeilsymbol gegen den Uhrzeigersinn).
5. Kehren Sie zum Reiter **Alle Seiten** oder **Handlungsbedarf** zurück, um die wieder geöffnete Aufgabe zu bearbeiten.

## What happens next?

Der Status der Empfehlung wechselt sofort zurück auf „Offen“, und die Lösungsquote Ihres Projekts wird automatisch entsprechend neu berechnet.

## Important notes

- Das Wiedereröffnen ist nützlich, wenn frühere Optimierungen durch CMS-Updates versehentlich überschrieben wurden.
- Die Reaktivierung verändert keine historischen Analyseläufe, sondern aktualisiert ausschließlich die operative Aufgabenliste.
- Reaktivierte Aufgaben werden bei den regulären redaktionellen Arbeitszyklen wieder wie gewohnt berücksichtigt.""",
    },
    {
        "id": "recommendation-evidence",
        "category": "recommendations",
        "metadata": {
            "id": "recommendation-evidence",
            "version": 1,
            "title": "Begründungen und Belege von Empfehlungen prüfen",
            "locale": "de",
            "visibility": "authenticated",
            "contexts": ["recommendations", "tasks", "projects"],
            "intents": [
                "belege für empfehlungen einsehen",
                "warum das wichtig ist erklärung",
                "llm begründung prüfen",
                "textzitate zu aufgaben finden",
            ],
            "keywords": [
                "belege",
                "begründung",
                "textzitate",
                "nachweis",
                "warum wichtig",
                "llm analyse",
            ],
            "suggested_prompts": [
                "Warum wurde diese Empfehlung für meine Seite erstellt?",
                "Wo sehe ich den Textauszug, der die Empfehlung ausgelöst hat?",
                "Was bedeutet der Abschnitt 'Warum das wichtig ist'?",
            ],
            "actions": ["open_recommendations"],
            "related_articles": ["evidence", "page-recommendations", "pdf-recommendations"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

GEOlyse liefert für jede Empfehlung konkrete Belege in Form von extrahierten Textzitaten, betroffenen Webadressen und einer verständlichen Begründung („Warum das wichtig ist“) bezüglich der Relevanz für KI-Suchmaschinen.

## Steps

1. Rufen Sie den Bereich **Empfehlungen** in Ihrem Projekt auf.
2. Klappen Sie die Karte der Webseite oder des PDF-Dokuments auf, das Sie untersuchen möchten.
3. Lesen Sie den Abschnitt **Warum das wichtig ist**, um die Auswirkungen auf das Ranking in KI-Suchmaschinen zu verstehen.
4. Klicken Sie auf **AI-Lösungsassistent anzeigen**, um den beanstandeten Textabschnitt im Originalwortlaut einzusehen.
5. Beachten Sie die verknüpften Kriterien-Tags (wie Evidence, Coverage oder Clarity), die den methodischen Ursprung der Bewertung aufzeigen.

## What happens next?

Anhand der exakten Textbelege können Redaktionsteams die betreffenden Stellen im CMS direkt ansteuern und gezielt überarbeiten.

## Important notes

- Alle Belege stammen aus Stufe 4 (LLM-Evaluation) auf Basis der beim Crawling gesicherten Textinhalte.
- Bemängelt eine Aufgabe fehlende Angaben (z. B. fehlende Bewerbungsfristen), zeigt der Belegbereich die unbeantwortete Nutzerfrage an.
- Mit der Schaltfläche zum Kopieren können Textauszüge und Lösungsvorschläge direkt an Fachabteilungen weitergegeben werden.""",
    },
    {
        "id": "page-recommendations",
        "category": "recommendations",
        "metadata": {
            "id": "page-recommendations",
            "version": 1,
            "title": "Seitenspezifische Empfehlungen umsetzen",
            "locale": "de",
            "visibility": "authenticated",
            "contexts": ["recommendations", "tasks", "projects"],
            "intents": [
                "seitenspezifische empfehlungen",
                "html webseiten optimieren",
                "landingpage für geo verbessern",
                "einzelne seite anpassen",
            ],
            "keywords": [
                "seitenspezifisch",
                "html seiten",
                "überschriften",
                "metadaten",
                "faq bereiche",
                "redaktionelle pflege",
            ],
            "suggested_prompts": [
                "Wie setze ich Empfehlungen für eine bestimmte Webseite um?",
                "Welche HTML-Anpassungen wirken sich am stärksten aus?",
                "Kann ich eine einzelne Seite nach der Bearbeitung neu bewerten?",
            ],
            "actions": ["open_recommendations"],
            "related_articles": ["recommendations-overview", "page-and-pdf-score-impact", "content-gaps"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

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
- Vergewissern Sie sich, dass die aktualisierte Webseite einen Status 200 liefert und ohne Login-Schranken öffentlich erreichbar ist.""",
    },
    {
        "id": "pdf-recommendations",
        "category": "recommendations",
        "metadata": {
            "id": "pdf-recommendations",
            "version": 1,
            "title": "PDF-Dokumente für KI-Suchmaschinen optimieren",
            "locale": "de",
            "visibility": "authenticated",
            "contexts": ["recommendations", "tasks", "projects"],
            "intents": [
                "pdf empfehlungen umsetzen",
                "pdf dokumente optimieren",
                "unlesbare pdf dateien beheben",
                "akademische pdfs lesbar machen",
            ],
            "keywords": [
                "pdf empfehlungen",
                "dokumentenoptimierung",
                "ocr",
                "textextraktion",
                "modulhandbücher",
                "prüfungsordnungen",
            ],
            "suggested_prompts": [
                "Wie behebe ich Empfehlungen zu PDF-Dokumenten?",
                "Warum werden reine Bild-Scans negativ bewertet?",
                "Was macht ein PDF-Dokument maschinenlesbar für KI-Modelle?",
            ],
            "actions": ["open_recommendations"],
            "related_articles": ["recommendations-overview", "page-and-pdf-score-impact", "clarity"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

PDF-Empfehlungen behandeln Formatierungs-, Extraktions- und Metadatenmängel in verlinkten Dokumenten wie Modulhandbüchern und Prüfungsordnungen, um sicherzustellen, dass KI-Modelle deren Textinhalte zuverlässig erfassen und zitieren können.

## Steps

1. Öffnen Sie die Ansicht **Empfehlungen** und achten Sie auf die PDF-Kennzeichnungen in der Aufgabenliste.
2. Prüfen Sie Aufgaben, die auf fehlende Textebenen, fehlende Dokumenttitel oder unstrukturierte Tabellen hinweisen.
3. Öffnen Sie das Quelldokument (z. B. in Word oder LaTeX) und exportieren Sie ein PDF mit nativer digitaler Textebene.
4. Definieren Sie klare Spaltenüberschriften in Tabellen und nutzen Sie echte Überschriftenformate (Überschrift 1, 2).
5. Ersetzen Sie die alte PDF-Datei auf Ihrem Webserver unter exakt derselben URL durch die korrigierte Fassung.
6. Markieren Sie die Aufgabe in GEOlyse als erledigt und planen Sie die nächste Analyse ein.

## What happens next?

In der PDF-Verarbeitungsstufe der Pipeline werden Textblöcke sauber extrahiert, sodass das LLM die volle Punktzahl für Evidence und Clarity vergeben kann.

## Important notes

- Reine Scan-PDFs ohne OCR-Textebene sind für KI-Crawler nahezu unsichtbar und senken die Projektbewertung drastisch.
- Eine kurze HTML-Zusammenfassung auf der verlinkenden Webseite erhöht die Auffindbarkeit von PDF-Inhalten zusätzlich.
- Gleichbleibende Dateinamen und URLs vermeiden verwaiste Dokumentverweise in den Indizes generativer Suchsysteme.""",
    },
    {
        "id": "content-gaps",
        "category": "recommendations",
        "metadata": {
            "id": "content-gaps",
            "version": 1,
            "title": "Thematische Inhaltslücken schließen",
            "locale": "de",
            "visibility": "authenticated",
            "contexts": ["recommendations", "tasks", "projects"],
            "intents": [
                "inhaltslücken identifizieren",
                "thematische lücken schließen",
                "unbeantwortete nutzerfragen ergänzen",
                "coverage durch inhalte verbessern",
            ],
            "keywords": [
                "inhaltslücken",
                "fehlende themen",
                "coverage lücken",
                "suchintention",
                "studienberatung faq",
                "curriculum details",
            ],
            "suggested_prompts": [
                "Was bedeutet 'Inhaltslücke' in den Empfehlungen?",
                "Wie finde ich heraus, welche Informationen auf meiner Seite fehlen?",
                "Welche fehlenden Angaben schaden dem GEO-Score am meisten?",
            ],
            "actions": ["open_recommendations"],
            "related_articles": ["coverage", "page-recommendations", "recommendation-priority"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Empfehlungen zu Inhaltslücken (Content Gaps) zeigen essenzielle Fragestellungen von Studieninteressierten und Forschenden auf, nach denen häufig gesucht wird, die jedoch auf Ihren analysierten Seiten fehlen oder nur unzureichend erläutert sind.

## Steps

1. Filtern Sie die Liste im Bereich **Empfehlungen** nach der Kategorie **Coverage**.
2. Untersuchen Sie Aufgaben mit der Kennzeichnung „Fehlende thematische Abdeckung“ oder „Inhaltslücke“.
3. Notieren Sie die beanstandeten Themenbereiche, etwa fehlende Angaben zu Praktikumsphasen, Sprachnachweisen oder Berufsfeldern.
4. Verfassen Sie präzise Abschnitte oder FAQ-Einträge auf den betreffenden Webseiten, die diese Punkte explizit beantworten.
5. Veröffentlichen Sie die Ergänzungen im CMS und markieren Sie die Aufgaben in GEOlyse als erledigt.
6. Starten Sie eine Analyse, um die geschlossenen Lücken vom System verifizieren zu lassen.

## What happens next?

Das Schließen inhaltlicher Lücken steigert den Coverage-Wert direkt und ermöglicht es KI-Systemen, Ihre Hochschule statt externer Portale als Quelle anzugeben.

## Important notes

- Fehlen Kerninformationen wie Gebühren oder Fristen auf Ihrer offiziellen Seite, greifen Chatbots auf Schätzungen dritter Portale zurück.
- Typische universitäre Lücken sind fehlende tabellarische Modulübersichten und unklare Vorgaben für internationale Bewerber.
- Strukturierte Fragen-und-Antworten-Bereiche (FAQs) eignen sich ideal zur schnellen Behebung identifizierter Inhaltslücken.""",
    },
    {
        "id": "citation-signals",
        "category": "recommendations",
        "metadata": {
            "id": "citation-signals",
            "version": 1,
            "title": "Zitationssignale und Quellennachweise ausbauen",
            "locale": "de",
            "visibility": "authenticated",
            "contexts": ["recommendations", "tasks", "projects"],
            "intents": [
                "zitationssignale ausbauen",
                "strukturierte quellenangaben einfügen",
                "inhalte zitierfähig machen",
                "citation empfehlungen beheben",
            ],
            "keywords": [
                "zitationssignale",
                "quellenangaben",
                "schema.org",
                "json-ld",
                "zitierfähigkeit",
                "referenzen",
            ],
            "suggested_prompts": [
                "Was sind Zitationssignal-Empfehlungen?",
                "Wie binde ich strukturierte Quellenangaben ein?",
                "Warum benötigen KI-Suchmaschinen eindeutige Zitationssignale?",
            ],
            "actions": ["open_recommendations"],
            "related_articles": ["citation", "authority", "recommendations-overview"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Empfehlungen zu Zitationssignalen leiten Sie an, maschinenlesbare Referenzen, strukturierte Schema.org-Auszeichnungen, Aktualisierungsdaten und Autorenangaben zu integrieren, damit KI-Suchmaschinen Ihre Texte zuverlässig zitieren und verlinken.

## Steps

1. Öffnen Sie die Ansicht **Empfehlungen** und filtern Sie nach Aufgaben der Kategorie **Citation**.
2. Ermitteln Sie Seiten mit fehlenden Veröffentlichungsdaten, fehlender Fakultätszuordnung oder fehlendem Schema-Markup.
3. Binden Sie standardisierte JSON-LD-Daten (z. B. Schemas für Course, Article oder EducationalOccupationalProgram) in die Seitenvorlage ein.
4. Fügen Sie einen deutlich sichtbaren Stand („Zuletzt aktualisiert am“) und Ansprechpartner der Fachabteilung hinzu.
5. Formulieren Sie Kernaussagen prägnant, sodass sie von KI-Suchmaschinen als wörtliche Zitate übernommen werden können.
6. Übernehmen Sie die Anpassungen ins CMS und markieren Sie die Empfehlung als erledigt.

## What happens next?

Generative Suchsysteme erfassen diese strukturierten Signale, stufen Ihre Seiten als verifizierte Primärquellen ein und betten sie als direkte Quellennachweise ein.

## Important notes

- Antwortmaschinen wie Perplexity und Google favorisieren Quellen, die transparente Datumsangaben und klare Urheber nennen.
- JSON-LD-Metadaten bieten maschinell prüfbare Fakten, die Parser vor dem Auswerten des Fließtexts erfassen.
- Änderungen an zentralen Vorlagen (Templates) lösen oft Zitationsprobleme auf Dutzenden Unterseiten gleichzeitig.""",
    },
    {
        "id": "global-tasks",
        "category": "recommendations",
        "metadata": {
            "id": "global-tasks",
            "version": 1,
            "title": "Aufgaben projektübergreifend verwalten",
            "locale": "de",
            "visibility": "authenticated",
            "contexts": ["tasks", "global", "recommendations"],
            "intents": [
                "globale aufgaben verwalten",
                "projektübergreifende aufgaben",
                "zentrale aufgabenliste",
                "alle offenen empfehlungen anzeigen",
            ],
            "keywords": [
                "globale aufgaben",
                "projektübergreifend",
                "backlog",
                "portfolio",
                "zentrale verwaltung",
                "aufgabenpool",
            ],
            "suggested_prompts": [
                "Wo sehe ich die Aufgaben aller meiner Projekte?",
                "Wie funktioniert der globale Aufgabenbereich?",
                "Kann ich Aufgaben nach Projekten filtern?",
            ],
            "actions": ["open_tasks", "open_recommendations"],
            "related_articles": ["recommendations-overview", "sorting-and-filtering", "recommendation-status"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Der globale Aufgabenbereich fasst die Empfehlungen sämtlicher in GEOlyse angelegter Projekte in einer zentralen Übersicht zusammen und ermöglicht Administratoren die hochschulweite Steuerung und Priorisierung aller Optimierungsmaßnahmen.

## Steps

1. Klicken Sie in der Hauptseitenleiste auf den Menüpunkt **Aufgaben**.
2. Betrachten Sie die aggregierten Metriken: Anzahl aktiver Projekte, offene Gesamtaufgaben und institutionelle Lösungsquote.
3. Nutzen Sie das **Projektauswahl-Menü**, um die Ansicht auf einen bestimmten Webbereich einzugrenzen oder alle Projekte gemeinsam zu prüfen.
4. Filtern Sie nach Priorität, um schwerwiegende Defizite über mehrere Fakultäten hinweg zu identifizieren.
5. Klicken Sie auf einen Eintrag, um direkt zur detaillierten Bearbeitungsansicht im jeweiligen Projekt zu springen.

## What happens next?

Die zentrale Aufgabenverwaltung stellt sicher, dass universitätsweite Qualitätsstandards eingehalten werden und Ressourcen dorthin fließen, wo die größten GEO-Defizite bestehen.

## Important notes

- Im Single-Admin-Modell von GEOlyse sieht der Administrator alle Projekte gebündelt in diesem gemeinsamen Aufgabenpool.
- Statusanpassungen (Erledigt oder Verworfen) im globalen Bereich synchronisieren sich sofort mit dem jeweiligen Projekt.
- Die Zählerstände aktualisieren sich dynamisch, sobald einzelne Projekt-Pipelines neue Durchläufe beenden.""",
    },
    {
        "id": "sorting-and-filtering",
        "category": "recommendations",
        "metadata": {
            "id": "sorting-and-filtering",
            "version": 1,
            "title": "Empfehlungen sortieren und filtern",
            "locale": "de",
            "visibility": "authenticated",
            "contexts": ["recommendations", "tasks", "projects"],
            "intents": [
                "empfehlungen filtern",
                "aufgaben sortieren",
                "empfehlungen durchsuchen",
                "bestimmte aufgaben finden",
            ],
            "keywords": [
                "sortierung",
                "filter",
                "suche",
                "prioritätsfilter",
                "reiter",
                "kategoriensuche",
            ],
            "suggested_prompts": [
                "Wie filtere ich Aufgaben nach ihrer Priorität?",
                "Kann ich nach Empfehlungen zu einer bestimmten URL suchen?",
                "Welche Sortieroptionen stehen im Aufgabenbereich bereit?",
            ],
            "actions": ["open_recommendations", "open_tasks"],
            "related_articles": ["global-tasks", "recommendation-priority", "recommendation-status"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Der Aufgabenbereich bietet vielseitige Sortierfunktionen, Schnellfilter-Reiter, Prioritätsfilter und eine Textsuche, mit denen Sie spezifische Webadressen, kritische Mängel und wirkungsvolle Quick Wins unmittelbar isolieren können.

## Steps

1. Rufen Sie die Ansicht **Empfehlungen** in Ihrem Projekt auf.
2. Wählen Sie einen der oberen **Schnellfilter-Reiter**: Alle Seiten, Quick Wins & Hohe Priorität, Handlungsbedarf oder Archiv.
3. Nutzen Sie das **Prioritäten-Menü**, um Aufgaben nach Hoch, Mittel oder Niedrig zu filtern.
4. Geben Sie Suchbegriffe in das **Suchfeld** ein, um nach URL-Fragmenten, Seitentiteln oder Begriffen in Aufgabenbeschreibungen zu suchen.
5. Nutzen Sie das **Sortier-Menü**, um Einträge nach höchster Priorität, Anzahl an Empfehlungen oder Analysedatum zu ordnen.

## What happens next?

Die Liste passt sich ohne Neuladen der Seite dynamisch an, sodass Sie Ihren redaktionellen Arbeitseinsatz exakt auf die gewünschten Aufgaben fokussieren können.

## Important notes

- Der Reiter „Quick Wins“ isoliert Seiten mit offenen hochprioritären Aufgaben, die ein besonders großes Punktepotenzial besitzen.
- Die Textsuche durchsucht sowohl Webadressen als auch die ausführlichen Begründungstexte aller Empfehlungen.
- Filterauswahlen bleiben innerhalb Ihrer aktuellen Browsersitzung erhalten, werden beim Neuladen der Seite jedoch zurückgesetzt.""",
    },
    {
        "id": "reanalyze-after-fix",
        "category": "recommendations",
        "metadata": {
            "id": "reanalyze-after-fix",
            "version": 1,
            "title": "Optimierungen durch erneute Analyse überprüfen",
            "locale": "de",
            "visibility": "authenticated",
            "contexts": ["recommendations", "tasks", "projects"],
            "intents": [
                "nach änderung neu analysieren",
                "empfehlungen verifizieren",
                "score nach webseiten änderung aktualisieren",
                "pipeline neuberechnung starten",
            ],
            "keywords": [
                "re-analyse",
                "verifikation",
                "pipeline durchlauf",
                "score neuberechnung",
                "seitenanalyse",
                "korrekturen bestätigen",
            ],
            "suggested_prompts": [
                "Warum muss ich nach Korrekturen eine erneute Analyse starten?",
                "Wie überprüfe ich, ob Inhaltsänderungen den Score verbessert haben?",
                "Sollte ich eine Einzelseiten-Analyse oder einen Gesamtlauf starten?",
            ],
            "actions": ["open_recommendations", "start_analysis"],
            "related_articles": ["mark-task-done", "score-update-timing", "score-change"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Eine erneute Analyse ist nach CMS-Korrekturen zwingend erforderlich, da GEOlyse die Live-Inhalte Ihrer Website auswertet; Ihr GEO-Score und der Status verifizierter Aufgaben aktualisieren sich erst, wenn die Pipeline die geänderten Seiten neu erfasst und bewertet.

## Steps

1. Veröffentlichen Sie alle redaktionellen, strukturellen und technischen Anpassungen live auf Ihrem Webserver.
2. Für Änderungen an einer einzelnen URL klicken Sie auf **Seite neu bewerten** im Kopfbereich des betreffenden URL-Akkordeons.
3. Für seitenübergreifende Überarbeitungen klicken Sie in der Projektkopfzeile auf **Analyse starten**.
4. Warten Sie den Durchlauf der Pipeline über die Stufen Extraktion, LLM-Scoring und Synthese ab.
5. Öffnen Sie nach Abschluss den Reiter **GEO-Score**, um den Punktezuwachs zu überprüfen und bestätigte Aufgaben im Archiv einzusehen.

## What happens next?

Die Pipeline bewertet die frischen Textstände anhand aller sechs Kriterien, archiviert erfolgreich gelöste Aufgaben automatisch und aktualisiert Ihren Gesamtwert.

## Important notes

- Änderungen in externen Redaktionssystemen wirken sich auf GEOlyse erst aus, wenn der Crawler die Seiten erfasst und bewertet hat.
- Die Einzelseitenanalyse liefert Ergebnisse in ein bis zwei Minuten, während Gesamtläufe auch alle Benchmark-Vergleiche neu berechnen.
- Bleibt ein gemeldetes Problem trotz Bearbeitung bestehen, verbleibt die Empfehlung im Status „Offen“.""",
    },
]
