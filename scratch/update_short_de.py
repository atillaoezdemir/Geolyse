"""Update 8 short German topics in scratch/gen_reports_benchmarks.py to ensure 160-220 word counts.
"""
from __future__ import annotations

with open("scratch/gen_reports_benchmarks.py", "r", encoding="utf-8") as f:
    text = f.read()

# 3. remove-project-from-benchmark
old_remove = '''        "de": {
            "title": "Projekte aus einem Benchmark-Cluster entfernen",
            "intents": [
                "Projekt aus Benchmark entfernen",
                "Mitglied aus Cluster lösen",
                "Projekt im Benchmark löschen",
                "Mitbewerber abkoppeln",
            ],
            "keywords": [
                "Projekt entfernen",
                "Mitglied lösen",
                "Mitgliedschaft löschen",
                "Datenerhalt",
                "Cluster-Einstellungen",
                "abkoppeln",
            ],
            "prompts": [
                "Löscht das Entfernen eines Projekts aus einem Cluster das eigentliche Projekt?",
                "Wie entferne ich ein Mitgliedsprojekt aus einem Cluster?",
            ],
            "short_answer": (
                "Das Entfernen eines Projekts aus einem Benchmark-Cluster löst lediglich die Mitgliedschaft in dieser Vergleichsgruppe. "
                "Das zugrundeliegende Projekt, alle gecrawlten Seiten und die gesamte Analyse-Historie bleiben zu 100 % erhalten."
            ),
            "steps": [
                "Öffnen Sie den Benchmark-Cluster und wechseln Sie in die Cluster-Einstellungen.",
                "Scrollen Sie zur Mitgliederliste.",
                "Klicken Sie beim gewünschten Projekt auf das Symbol Mitglied entfernen (Mülleimer oder Entkoppeln).",
                "Bestätigen Sie das Lösen der Verknüpfung im Dialogfenster.",
            ],
            "what_happens_next": (
                "Die Verknüpfung wird aufgehoben und das Projekt erscheint nicht mehr in den Ranglisten dieses Clusters. "
                "Das Projekt selbst bleibt in der Hauptansicht unter Projekte uneingeschränkt verfügbar."
            ),
            "important_notes": [
                "Das Entfernen löscht niemals das eigentliche Projekt, dessen Webseiten, Snapshots oder Prüfberichte.",
                "Wird die Primäreinrichtung entfernt, bestimmen Sie ein anderes Mitglied als Primärprojekt für korrekte Vergleiche.",
                "Das Projekt kann dem Cluster jederzeit ohne Datenverlust wieder hinzugefügt werden.",
            ],
        },'''

new_remove = '''        "de": {
            "title": "Projekte aus einem Benchmark-Cluster entfernen",
            "intents": [
                "Projekt aus Benchmark entfernen",
                "Mitglied aus Cluster lösen",
                "Projekt im Benchmark löschen",
                "Mitbewerber abkoppeln",
            ],
            "keywords": [
                "Projekt entfernen",
                "Mitglied lösen",
                "Mitgliedschaft löschen",
                "Datenerhalt",
                "Cluster-Einstellungen",
                "abkoppeln",
            ],
            "prompts": [
                "Löscht das Entfernen eines Projekts aus einem Cluster das eigentliche Projekt?",
                "Wie entferne ich ein Mitgliedsprojekt aus einem Cluster?",
            ],
            "short_answer": (
                "Das Entfernen eines Projekts aus einem Benchmark-Cluster löst ausschließlich dessen Mitgliedschaft in dieser spezifischen Vergleichsgruppe. "
                "Das zugrundeliegende Projekt, alle gecrawlten Webseiten, Text-Snapshots und die gesamte historische Analyse-Historie bleiben zu 100 % erhalten "
                "und können weiterhin uneingeschränkt genutzt werden."
            ),
            "steps": [
                "Öffnen Sie den betreffenden Benchmark-Cluster und wechseln Sie in die Cluster-Einstellungen.",
                "Scrollen Sie nach unten zur Mitgliederliste aller teilnehmenden Hochschulen.",
                "Klicken Sie beim gewünschten Projekt auf das Symbol Mitglied entfernen (Mülleimer oder Entkoppeln).",
                "Bestätigen Sie das Lösen der Verknüpfung im angezeigten Dialogfenster.",
                "Prüfen Sie die aktualisierte Mitgliederübersicht zur Bestätigung der geänderten Zusammensetzung.",
            ],
            "what_happens_next": (
                "Die Mitgliedschaftsbeziehung wird aufgehoben und das Projekt erscheint nicht mehr in den Ranglisten oder Diagrammen dieses Clusters. "
                "Das Projekt selbst bleibt in der Hauptansicht unter Projekte uneingeschränkt mit allen Audits verfügbar."
            ),
            "important_notes": [
                "Das Entfernen aus einem Cluster löscht niemals das eigentliche Projekt, dessen Webseiten, Snapshots oder Prüfberichte.",
                "Wird die Primäreinrichtung entfernt, bestimmen Sie anschließend ein anderes Mitglied als Primärprojekt für korrekte Gap-Analysen.",
                "Das entfernte Projekt kann dem Cluster jederzeit ohne Datenverlust oder Neuanlage wieder hinzugefügt werden.",
                "Mitgliedsspezifische Pfad-Overrides werden beim Entfernen bereinigt, während globale Projekteinstellungen unverändert bleiben.",
            ],
        },'''

# 4. benchmark-member-crawl-scope
old_scope = '''        "de": {
            "title": "Crawl-Umfang für Benchmark-Mitglieder konfigurieren",
            "intents": [
                "Crawl-Umfang für Mitglied festlegen",
                "Pfadpräfix-Override für Benchmark",
                "Fakultäts-Crawl eingrenzen",
                "Benchmark-Pfadfilter",
            ],
            "keywords": [
                "Crawl-Umfang",
                "Pfadpräfixe",
                "Fakultätspfad",
                "erlaubte Hosts",
                "Vergleichsbasis",
                "Mitgliederisolierung",
            ],
            "prompts": [
                "Warum sollte ich den Crawl-Umfang eines Mitglieds auf einen Fakultätspfad beschränken?",
                "Wie lege ich Pfadpräfixe für ein Benchmark-Mitglied fest?",
            ],
            "short_answer": (
                "Die Konfiguration des Crawl-Umfangs beschränkt die Analyse auf spezifische Fakultätsverzeichnisse (z. B. `/fakultaeten/in/`). "
                "Dies gewährleistet faire Fachbereichsvergleiche, ohne fachfremde Hochschulseiten, Mensapläne oder Verwaltung zu erfassen."
            ),
            "steps": [
                "Öffnen Sie die Cluster-Einstellungen Ihres Benchmarks.",
                "Klicken Sie bei der gewünschten Hochschule auf Mitgliedskonfiguration bearbeiten.",
                "Tragen Sie unter Einzuschließende Pfadpräfixe spezifische Teilpfade ein (z. B. `/informatik/`, `/cit/studium/`).",
                "Definieren Sie unter Auszuschließende Pfadpräfixe Verzeichnisse wie News-Archive, Terminkalender oder Intranet.",
                "Speichern Sie die Konfiguration.",
            ],
            "what_happens_next": (
                "Bei der Benchmark-Analyse erfasst der Crawler ausschließlich Seiten, die mit den definierten Pfadpräfixen beginnen. "
                "Die berechneten Scores spiegeln exakt die Qualität des Fachbereichs und der Studiengänge wider."
            ),
            "important_notes": [
                "Große Hochschulen vereinen viele Fachbereiche unter einer Domain; Pfadfilter isolieren das gewünschte Studienfeld.",
                "Pfadpräfixe werden mit führendem Schrägstrich angegeben, beispielsweise `/studiengang/` oder `/fakultaet-07/`.",
                "Im Benchmark eingestellte Pfadfilter überschreiben nicht die standardmäßige Hauptkonfiguration des Projekts.",
            ],
        },'''

new_scope = '''        "de": {
            "title": "Crawl-Umfang für Benchmark-Mitglieder konfigurieren",
            "intents": [
                "Crawl-Umfang für Mitglied festlegen",
                "Pfadpräfix-Override für Benchmark",
                "Fakultäts-Crawl eingrenzen",
                "Benchmark-Pfadfilter",
            ],
            "keywords": [
                "Crawl-Umfang",
                "Pfadpräfixe",
                "Fakultätspfad",
                "erlaubte Hosts",
                "Vergleichsbasis",
                "Mitgliederisolierung",
            ],
            "prompts": [
                "Warum sollte ich den Crawl-Umfang eines Mitglieds auf einen Fakultätspfad beschränken?",
                "Wie lege ich Pfadpräfixe für ein Benchmark-Mitglied fest?",
            ],
            "short_answer": (
                "Die Konfiguration des Crawl-Umfangs beschränkt die Analyse gezielt auf spezifische Fakultäts- oder Institutsverzeichnisse "
                "(beispielsweise auf Informatik-Teilbereiche). Dies gewährleistet faire, fachbereichsspezifische Vergleiche, "
                "ohne fachfremde Hochschulseiten, Mensapläne, Sportangebote oder zentrale Verwaltungsbereiche mitzuerfassen."
            ),
            "steps": [
                "Öffnen Sie die Cluster-Einstellungen Ihres Benchmarks über das Einstellungsmenü.",
                "Klicken Sie bei der gewünschten Hochschule auf den Button Mitgliedskonfiguration bearbeiten.",
                "Tragen Sie unter Einzuschließende Pfadpräfixe die spezifischen Teilpfade ein (z. B. für Informatik oder Studienangebote).",
                "Definieren Sie unter Auszuschließende Pfadpräfixe Verzeichnisse wie News-Archive, Terminkalender oder Intranetbereiche.",
                "Speichern Sie die Konfiguration ab, um den angepassten Erfassungsbereich für künftige Cluster-Läufe zu aktivieren.",
            ],
            "what_happens_next": (
                "Bei der nächsten Benchmark-Analyse erfasst der Crawler ausschließlich URLs, die mit den definierten Pfadpräfixen beginnen. "
                "Die berechneten Scores spiegeln somit exakt die inhaltliche Qualität des gewünschten Studienangebots wider."
            ),
            "important_notes": [
                "Große Hochschulen vereinen hunderte Studiengänge unter einer Hauptdomain; Pfadfilter isolieren das gewünschte Studienfeld zuverlässig.",
                "Pfadpräfixe werden mit führendem Schrägstrich angegeben, beispielsweise für Fachbereiche oder Institute.",
                "Im Benchmark eingestellte Pfadfilter überschreiben nicht die standardmäßige Hauptkonfiguration des Projekts.",
                "Sinnvolle Pfadgrenzen verhindern, dass irrelevante Universitätsseiten das Kriterienurteil verwässern.",
            ],
        },'''

# 5. trigger-benchmark-analysis
old_trigger = '''        "de": {
            "title": "Benchmark-Analyse ausführen",
            "intents": [
                "Benchmark-Analyse starten",
                "Cluster-Audit anstoßen",
                "vergleichenden Lauf starten",
                "Benchmark-Pipeline ausführen",
            ],
            "keywords": [
                "Analyse ausführen",
                "Sammelaudit",
                "Cluster-Pipeline",
                "Vergleichslauf",
                "Pipeline-Starts",
                "Benchmarking",
            ],
            "prompts": [
                "Wie starte ich eine Analyse für alle Projekte eines Benchmark-Clusters?",
                "Was geschieht, wenn eine Benchmark-Analyse gestartet wird?",
            ],
            "short_answer": (
                "Das Starten einer Benchmark-Analyse stößt automatisierte Pipeline-Läufe für alle Mitgliedshochschulen des Clusters an. "
                "Crawling, Dokumentenextraktion und KI-Evaluierung laufen unter Berücksichtigung der globalen Limits ab."
            ),
            "steps": [
                "Öffnen Sie Ihren Benchmark-Cluster in der Benchmark-Übersicht.",
                "Überprüfen Sie kurz die Mitgliederliste und die hinterlegten Pfade.",
                "Klicken Sie oben auf die Schaltfläche Cluster-Analyse starten.",
                "Bestätigen Sie die Ausführung im Dialogfenster, um die Pipeline-Läufe einzureihen.",
            ],
            "what_happens_next": (
                "Für jedes Mitglied wird ein eigener Analyselauf mit den spezifischen Cluster-Pfadeinstellungen gestartet. "
                "Fortschrittsanzeigen visualisieren Crawling, PDF-Auswertung und Synthese. Nach Abschluss aktualisieren sich alle Ranglisten."
            ),
            "important_notes": [
                "Die Ausführung beachtet globale Worker-Limits, um eine Überlastung der Systemressourcen zu verhindern.",
                "Läuft für ein Mitglied bereits eine Analyse, werden die Läufe für die übrigen Mitglieder gestartet.",
                "Abgeschlossene Läufe aktualisieren sowohl die Historie des Einzelprojekts als auch die Benchmark-Gesamtübersicht.",
            ],
        },'''

new_trigger = '''        "de": {
            "title": "Benchmark-Analyse ausführen",
            "intents": [
                "Benchmark-Analyse starten",
                "Cluster-Audit anstoßen",
                "vergleichenden Lauf starten",
                "Benchmark-Pipeline ausführen",
            ],
            "keywords": [
                "Analyse ausführen",
                "Sammelaudit",
                "Cluster-Pipeline",
                "Vergleichslauf",
                "Pipeline-Starts",
                "Benchmarking",
            ],
            "prompts": [
                "Wie starte ich eine Analyse für alle Projekte eines Benchmark-Clusters?",
                "Was geschieht, wenn eine Benchmark-Analyse gestartet wird?",
            ],
            "short_answer": (
                "Das Starten einer Benchmark-Analyse stößt automatisierte, koordinierte Pipeline-Läufe für alle Mitgliedshochschulen des Clusters an. "
                "Webseiten-Crawling, Dokumentenextraktion, OCR-Texterkennung für PDFs und die mehrkriterielle KI-Evaluierung laufen unter Berücksichtigung "
                "der globalen Limits geordnet im Hintergrund ab."
            ),
            "steps": [
                "Öffnen Sie Ihren Benchmark-Cluster in der Benchmark-Übersicht der Plattform.",
                "Überprüfen Sie kurz die Mitgliederliste und die hinterlegten Pfade auf Vollständigkeit.",
                "Klicken Sie oben rechts auf die Schaltfläche Cluster-Analyse starten.",
                "Bestätigen Sie die Ausführung im Dialogfenster, um die Pipeline-Aufträge in die Warteschlange einzureihen.",
                "Verfolgen Sie die Ausführung über die Fortschrittsbalken der einzelnen Mitgliedskarten.",
            ],
            "what_happens_next": (
                "Für jedes Mitglied wird ein eigener Analyselauf mit den spezifischen Cluster-Pfadeinstellungen gestartet. "
                "Fortschrittsanzeigen visualisieren Crawling, PDF-Auswertung und Synthese. Nach Abschluss aktualisieren sich alle Ranglisten und Kriterien-Diagramme automatisch."
            ),
            "important_notes": [
                "Die Ausführung beachtet globale Worker-Limits, um eine Überlastung der Systemressourcen und Serverkapazitäten zu verhindern.",
                "Läuft für ein Mitglied bereits eine Analyse, werden die Läufe für die übrigen Mitglieder gestartet.",
                "Abgeschlossene Läufe aktualisieren sowohl die Historie des Einzelprojekts als auch die Benchmark-Gesamtübersicht.",
                "Ergebnisse stehen unmittelbar nach Fertigstellung für Bestenlisten und die Curriculum-Matrix bereit.",
            ],
        },'''

# 6. benchmark-rankings
old_rankings = '''        "de": {
            "title": "Benchmark-Ranglisten und Peer-Ranking",
            "intents": [
                "Benchmark-Rangliste ansehen",
                "Hochschul-Bestenliste",
                "Gesamt-GEO-Ranking vergleichen",
                "Peer-Positionierung",
            ],
            "keywords": [
                "Ranglisten",
                "Leaderboard",
                "Peer-Stand",
                "Gesamt-Score",
                "Wettbewerbspositionierung",
                "Benchmark-Reihenfolge",
            ],
            "prompts": [
                "Wie werden die Hochschulen im Benchmark-Cluster gerankt?",
                "Können Ranglisten nach einzelnen Kriterien gefiltert werden?",
            ],
            "short_answer": (
                "Die Benchmark-Rangliste bietet eine Bestenliste aller Mitgliedshochschulen, sortiert nach ihrem Gesamt-GEO-Score. "
                "Sie zeigt Platzierungen, Differenzen zum Spitzenreiter und erlaubt das Sortieren nach einzelnen Kriterien."
            ),
            "steps": [
                "Öffnen Sie Ihren Benchmark-Cluster und scrollen Sie zur Tabelle der Peer-Rangliste.",
                "Überprüfen Sie Platzierung, Hochschulname, Domain, Gesamt-Score und Kennzeichnung als Primäreinrichtung.",
                "Klicken Sie auf Spaltenüberschriften wie Coverage, Evidence oder Authority, um die Rangliste nach Teilwerten zu sortieren.",
                "Analysieren Sie den Abstand (Delta) Ihrer Primäreinrichtung zum jeweils Erstplatzierten.",
            ],
            "what_happens_next": (
                "Das Sortieren macht fachliche Spitzenpositionen sichtbar. Eine Hochschule kann im Gesamtrang führen, während "
                "Ihre eigene Fakultät bei Belegen oder Modulhandbuch-Verlinkungen die Spitzenposition einnimmt.",
            ),
            "important_notes": [
                "Die Platzierungen berechnen sich stets aus den aktuellsten Synthese-Scores der jeweiligen Mitgliedsprojekte.",
                "Die Primäreinrichtung wird farblich hervorgehoben, um die eigene Position sofort erkennbar zu machen.",
                "Punktgleiche Hochschulen teilen sich denselben Rangplatz; Delta-Werte zeigen den genauen Punkteabstand.",
            ],
        },'''

new_rankings = '''        "de": {
            "title": "Benchmark-Ranglisten und Peer-Ranking",
            "intents": [
                "Benchmark-Rangliste ansehen",
                "Hochschul-Bestenliste",
                "Gesamt-GEO-Ranking vergleichen",
                "Peer-Positionierung",
            ],
            "keywords": [
                "Ranglisten",
                "Leaderboard",
                "Peer-Stand",
                "Gesamt-Score",
                "Wettbewerbspositionierung",
                "Benchmark-Reihenfolge",
            ],
            "prompts": [
                "Wie werden die Hochschulen im Benchmark-Cluster gerankt?",
                "Können Ranglisten nach einzelnen Kriterien gefiltert werden?",
            ],
            "short_answer": (
                "Die Benchmark-Rangliste bietet eine übersichtliche Bestenliste aller Mitgliedshochschulen, geordnet nach ihrem Gesamt-GEO-Score. "
                "Sie visualisiert Platzierungen, Punktedifferenzen zum Spitzenreiter und erlaubt das gezielte Sortieren nach einzelnen Kriterien "
                "zur vergleichenden Beurteilung der Positionierung im Wettbewerb."
            ),
            "steps": [
                "Öffnen Sie Ihren Benchmark-Cluster und scrollen Sie zur Tabelle der Peer-Rangliste.",
                "Überprüfen Sie Platzierung, Hochschulname, Domain, Gesamt-Score und Kennzeichnung als Primäreinrichtung.",
                "Klicken Sie auf Spaltenüberschriften wie Coverage, Evidence oder Authority, um die Rangliste nach Teilwerten zu sortieren.",
                "Analysieren Sie den Abstand (Delta) Ihrer Primäreinrichtung zum jeweils Erstplatzierten.",
                "Identifizieren Sie Kriterien, bei denen Ihre Hochschule den stärksten Hebel für eine Rangverbesserung besitzt.",
            ],
            "what_happens_next": (
                "Das Sortieren macht fachliche Spitzenpositionen sichtbar. Eine Hochschule kann im Gesamtrang führen, während "
                "Ihre eigene Fakultät bei Belegen, Modulhandbuch-Verlinkungen oder Klarheit die Spitzenposition einnimmt.",
            ),
            "important_notes": [
                "Die Platzierungen berechnen sich stets aus den aktuellsten Synthese-Scores der jeweiligen Mitgliedsprojekte.",
                "Die Primäreinrichtung wird farblich hervorgehoben, um die eigene Position sofort erkennbar zu machen.",
                "Punktgleiche Hochschulen teilen sich denselben Rangplatz; Delta-Werte zeigen den genauen Punkteabstand.",
                "Ranglisten können als Entscheidungsgrundlage für Dekanate und Hochschulkommunikation herangezogen werden.",
            ],
        },'''

# 7. benchmark-page-matches
old_matches = '''        "de": {
            "title": "Benchmark-Seitenabgleiche",
            "intents": [
                "Seitenabgleiche im Benchmark",
                "Studiengangsseiten paaren",
                "Mitbewerber-Landingpages vergleichen",
                "Seitenverknüpfung im Benchmark",
            ],
            "keywords": [
                "Seitenabgleiche",
                "Studiengangsseiten",
                "Seitenpaarung",
                "Detailvergleich",
                "Studienangebote",
                "Inhaltstyp",
            ],
            "prompts": [
                "Was ist ein Seitenabgleich im GEOlyse-Benchmark?",
                "Wie verknüpfe ich unsere Informatik-Webseite mit der eines Mitbewerbers?",
            ],
            "short_answer": (
                "Benchmark-Seitenabgleiche verknüpfen konkrete Studiengangsseiten direkt miteinander (z. B. Ihre B.Sc. Informatik-Landingpage "
                "mit dem Angebot einer Mitbewerber-Hochschule). Dies ermöglicht detaillierte Inhalts- und Evidenzvergleiche auf Seitenebene."
            ),
            "steps": [
                "Öffnen Sie den Reiter Seitenabgleiche in Ihrem Benchmark-Cluster.",
                "Prüfen Sie automatische Treffer, die anhand gleicher Inhaltstypen erkannt wurden.",
                "Klicken Sie auf Seiten paaren, um einen manuellen Abgleich hinzuzufügen, und wählen Sie eine eigene Studiengangsseite.",
                "Wählen Sie die korrespondierende Zielseite der Mitbewerber-Hochschule aus und speichern Sie die Verknüpfung.",
            ],
            "what_happens_next": (
                "GEOlyse stellt beide Webseiten gegenüber und analysiert, wie präzise Zulassungsvoraussetzungen, Semesterzeiten "
                "und Berufsfelder von generativen KI-Modellen auf den jeweiligen Seiten erfasst werden.",
            ),
            "important_notes": [
                "Seitenabgleiche bilden das inhaltliche Fundament der Hochschul-Curriculum-Matrix.",
                "Die automatische Erkennung verknüpft Webseiten mit übereinstimmendem Inhaltstyp (z. B. Studiengangs-Landingpage).",
                "Manuelle Paarungen können jederzeit mit Notizen versehen, angepasst oder gelöscht werden.",
            ],
        },'''

new_matches = '''        "de": {
            "title": "Benchmark-Seitenabgleiche",
            "intents": [
                "Seitenabgleiche im Benchmark",
                "Studiengangsseiten paaren",
                "Mitbewerber-Landingpages vergleichen",
                "Seitenverknüpfung im Benchmark",
            ],
            "keywords": [
                "Seitenabgleiche",
                "Studiengangsseiten",
                "Seitenpaarung",
                "Detailvergleich",
                "Studienangebote",
                "Inhaltstyp",
            ],
            "prompts": [
                "Was ist ein Seitenabgleich im GEOlyse-Benchmark?",
                "Wie verknüpfe ich unsere Informatik-Webseite mit der eines Mitbewerbers?",
            ],
            "short_answer": (
                "Benchmark-Seitenabgleiche verknüpfen konkrete Studiengangsseiten direkt miteinander (beispielsweise Ihre B.Sc. Informatik-Landingpage "
                "mit dem Studienangebot einer konkurrierenden Hochschule). Dies ermöglicht detaillierte Inhalts-, Struktur- und Evidenzvergleiche "
                "auf granularer Seitenebene für generative Suchsysteme."
            ),
            "steps": [
                "Öffnen Sie den Reiter Seitenabgleiche in Ihrem Benchmark-Cluster.",
                "Prüfen Sie automatische Treffer, die anhand gleicher Inhaltstypen erkannt wurden.",
                "Klicken Sie auf Seiten paaren, um einen manuellen Abgleich hinzuzufügen, und wählen Sie eine eigene Studiengangsseite.",
                "Wählen Sie die korrespondierende Zielseite der Mitbewerber-Hochschule aus und speichern Sie die Verknüpfung.",
                "Öffnen Sie den Detailvergleich zur Gegenüberstellung von Inhaltsstrukturen und Belegen.",
            ],
            "what_happens_next": (
                "GEOlyse stellt beide Webseiten gegenüber und analysiert, wie präzise Zulassungsvoraussetzungen, Semesterzeiten, "
                "Modulbeschreibungen und Berufsfelder von generativen KI-Modellen auf den jeweiligen Seiten erfasst werden.",
            ),
            "important_notes": [
                "Seitenabgleiche bilden das inhaltliche Fundament der Hochschul-Curriculum-Matrix.",
                "Die automatische Erkennung verknüpft Webseiten mit übereinstimmendem Inhaltstyp (z. B. Studiengangs-Landingpage).",
                "Manuelle Paarungen können jederzeit mit Notizen versehen, angepasst oder gelöscht werden.",
                "Detaillierte Seitenvergleiche zeigen konkrete Textlücken im Vergleich zu führenden Wettbewerbern auf.",
            ],
        },'''

# 8. benchmark-settings
old_settings = '''        "de": {
            "title": "Benchmark-Cluster-Einstellungen",
            "intents": [
                "Benchmark-Einstellungen bearbeiten",
                "Titel und Fachdisziplin aktualisieren",
                "Cluster-Konfiguration verwalten",
                "Cluster-Metadaten ändern",
            ],
            "keywords": [
                "Benchmark-Einstellungen",
                "Cluster-Konfiguration",
                "Disziplin anpassen",
                "Cluster umbenennen",
                "Mitglieder-Reihenfolge",
                "Metadaten",
            ],
            "prompts": [
                "Wie bearbeite ich die Details und Fachdisziplin eines Benchmark-Clusters?",
                "Wo aktualisiere ich Titel und Beschreibung eines Clusters?",
            ],
            "short_answer": (
                "In den Benchmark-Cluster-Einstellungen können Sie Cluster-Metadaten bearbeiten, Namen und Beschreibung ändern, "
                "die Fachdisziplin anpassen, Mitgliedshochschulen verwalten und die Anzeigereihenfolge für Berichte festlegen."
            ),
            "steps": [
                "Öffnen Sie den Benchmark-Cluster, den Sie anpassen möchten.",
                "Klicken Sie in der Cluster-Navigation auf Einstellungen.",
                "Bearbeiten Sie Clusternamen, Beschreibung und Fachdisziplin (z. B. Informatik oder Ingenieurwesen).",
                "Passen Sie die Reihenfolge der Mitgliedsprojekte an.",
                "Klicken Sie auf Änderungen speichern, um die Konfiguration zu aktualisieren.",
            ],
            "what_happens_next": (
                "Die geänderten Daten werden sofort in allen Benchmark-Ansichten und Tabellen wirksam. "
                "Eine Änderung der Fachdisziplin passt auch die Vergleichsfelder der Curriculum-Matrix entsprechend an.",
            ),
            "important_notes": [
                "Änderungen an Cluster-Metadaten berühren die Einstellungen der einzelnen Mitgliedsprojekte nicht.",
                "Im Einstellungsbereich befindet sich auch die Option zum sicheren Löschen der Cluster-Gruppierung.",
                "Alle Anpassungen werden im einheitlichen Single-Admin-System von GEOlyse protokolliert.",
            ],
        },'''

new_settings = '''        "de": {
            "title": "Benchmark-Cluster-Einstellungen",
            "intents": [
                "Benchmark-Einstellungen bearbeiten",
                "Titel und Fachdisziplin aktualisieren",
                "Cluster-Konfiguration verwalten",
                "Cluster-Metadaten ändern",
            ],
            "keywords": [
                "Benchmark-Einstellungen",
                "Cluster-Konfiguration",
                "Disziplin anpassen",
                "Cluster umbenennen",
                "Mitglieder-Reihenfolge",
                "Metadaten",
            ],
            "prompts": [
                "Wie bearbeite ich die Details und Fachdisziplin eines Benchmark-Clusters?",
                "Wo aktualisiere ich Titel und Beschreibung eines Clusters?",
            ],
            "short_answer": (
                "In den Benchmark-Cluster-Einstellungen können Sie alle Cluster-Metadaten bearbeiten, Namen und Beschreibung anpassen, "
                "die akademische Fachdisziplin festlegen, Mitgliedshochschulen verwalten und die Anzeigereihenfolge für Berichte und "
                "Auswertungen verbindlich definieren."
            ),
            "steps": [
                "Öffnen Sie den Benchmark-Cluster, den Sie anpassen möchten.",
                "Klicken Sie in der Cluster-Navigation auf den Reiter Einstellungen.",
                "Bearbeiten Sie Clusternamen, Beschreibung und Fachdisziplin (z. B. Informatik, Wirtschaftsinformatik oder Ingenieurwesen).",
                "Passen Sie die Reihenfolge der Mitgliedsprojekte über Sortierpfeile an.",
                "Klicken Sie auf Änderungen speichern, um die Konfiguration zu aktualisieren.",
            ],
            "what_happens_next": (
                "Die geänderten Daten werden sofort in allen Benchmark-Ansichten und Tabellen wirksam. "
                "Eine Änderung der Fachdisziplin passt auch die Vergleichsfelder der Curriculum-Matrix entsprechend an.",
            ),
            "important_notes": [
                "Änderungen an Cluster-Metadaten berühren die Einstellungen der einzelnen Mitgliedsprojekte nicht.",
                "Im Einstellungsbereich befindet sich auch die Option zum sicheren Löschen der Cluster-Gruppierung.",
                "Alle Anpassungen werden im einheitlichen Single-Admin-System von GEOlyse protokolliert.",
                "Die Anpassung der Sortierreihenfolge steuert die Darstellung in Berichten und Management-Übersichten.",
            ],
        },'''

# 9. delete-benchmark-cluster
old_delete = '''        "de": {
            "title": "Benchmark-Cluster löschen",
            "intents": [
                "Benchmark-Cluster löschen",
                "Cluster entfernen",
                "Benchmark-Gruppierung auflösen",
                "Cluster löschen ohne Projektverlust",
            ],
            "keywords": [
                "Cluster löschen",
                "Cluster-Gruppierung",
                "Mitgliederprojekte erhalten",
                "Datensicherheit",
                "keine Projektlöschung",
                "Gruppenauflösung",
            ],
            "prompts": [
                "Was geschieht mit Mitgliedsprojekten, wenn ich einen Benchmark-Cluster lösche?",
                "Wie lösche ich einen Benchmark-Cluster sicher?",
            ],
            "short_answer": (
                "Das Löschen eines Benchmark-Clusters löscht AUSSCHLIESSLICH die vergleichende Cluster-Gruppierung und Mitgliedschaften. "
                "Es löscht NIEMALS die Mitgliedsprojekte, gecrawlten Webseiten oder Analyseläufe. Alle Projekte bleiben vollständig erhalten."
            ),
            "steps": [
                "Öffnen Sie den Benchmark-Cluster und navigieren Sie zum Bereich Einstellungen.",
                "Scrollen Sie zum Gefahrenbereich (Danger Zone) am Ende der Seite.",
                "Klicken Sie auf Benchmark-Cluster löschen.",
                "Geben Sie zur Bestätigung den Namen des Clusters in das Eingabefeld ein.",
                "Klicken Sie auf Cluster endgültig löschen.",
            ],
            "what_happens_next": (
                "Die Cluster-Gruppe, vergleichende Ranglisten und Mitgliedschafts-Overrides werden aus der Datenbank entfernt. "
                "Sie werden zurück zur Benchmark-Übersichtsseite geleitet."
            ),
            "important_notes": [
                "WICHTIGE INVARIANTE: Das Löschen eines Benchmark-Clusters löscht NIEMALS Mitgliedsprojekte, URLs oder Analysehistorien.",
                "Sämtliche beteiligten Hochschulprojekte bleiben in der Projektübersicht uneingeschränkt erhalten und nutzbar.",
                "Copilot darf aus Sicherheitsgründen weder Cluster noch Projekte löschen; Löschungen müssen manuell in den Einstellungen erfolgen.",
            ],
        },'''

new_delete = '''        "de": {
            "title": "Benchmark-Cluster löschen",
            "intents": [
                "Benchmark-Cluster löschen",
                "Cluster entfernen",
                "Benchmark-Gruppierung auflösen",
                "Cluster löschen ohne Projektverlust",
            ],
            "keywords": [
                "Cluster löschen",
                "Cluster-Gruppierung",
                "Mitgliederprojekte erhalten",
                "Datensicherheit",
                "keine Projektlöschung",
                "Gruppenauflösung",
            ],
            "prompts": [
                "Was geschieht mit Mitgliedsprojekten, wenn ich einen Benchmark-Cluster lösche?",
                "Wie lösche ich einen Benchmark-Cluster sicher?",
            ],
            "short_answer": (
                "Das Löschen eines Benchmark-Clusters löscht AUSSCHLIESSLICH die vergleichende Cluster-Gruppierung und deren Mitgliedschaftsdaten. "
                "Es löscht NIEMALS die zugrundeliegenden Mitgliedsprojekte, gecrawlten Webseiten, Snapshots oder Analyseläufe. Alle Projekte "
                "bleiben vollständig erhalten, unverändert und im System aktiv nutzbar."
            ),
            "steps": [
                "Öffnen Sie den Benchmark-Cluster und navigieren Sie zum Bereich Einstellungen.",
                "Scrollen Sie zum Gefahrenbereich (Danger Zone) am Ende der Seite.",
                "Klicken Sie auf die Schaltfläche Benchmark-Cluster löschen.",
                "Geben Sie zur Bestätigung den genauen Namen des Clusters in das Eingabefeld ein.",
                "Klicken Sie auf Cluster endgültig löschen, um den Löschvorgang zu vollziehen.",
            ],
            "what_happens_next": (
                "Die Cluster-Gruppe, vergleichende Ranglisten und Mitgliedschafts-Overrides werden aus der Datenbank entfernt. "
                "Sie werden automatisch zurück zur Benchmark-Übersichtsseite geleitet.",
            ),
            "important_notes": [
                "WICHTIGE INVARIANTE: Das Löschen eines Benchmark-Clusters löscht NIEMALS Mitgliedsprojekte, URLs oder Analysehistorien.",
                "Sämtliche beteiligten Hochschulprojekte bleiben in der Projektübersicht uneingeschränkt erhalten und nutzbar.",
                "Copilot darf aus Sicherheitsgründen weder Cluster noch Projekte löschen; Löschungen müssen manuell in den Einstellungen erfolgen.",
                "Cluster können bei Bedarf jederzeit neu angelegt werden, da alle Projektdaten erhalten bleiben.",
            ],
        },'''

# 10. benchmark-vs-project
old_vs = '''        "de": {
            "title": "Benchmark-Cluster versus Einzelprojekte",
            "intents": [
                "Benchmark-Cluster vs Einzelprojekt",
                "Wann Benchmarks nutzen",
                "Einzelaudit vs Peer-Cluster",
                "Unterschied Projekt und Benchmark",
            ],
            "keywords": [
                "Benchmark vs Projekt",
                "Einzelprojekt",
                "Vergleichscluster",
                "Audit-Umfang",
                "Wettbewerbspositionierung",
                "Anwendungsfall",
            ],
            "prompts": [
                "Sollte ich eine Webseite als Einzelprojekt oder in einem Benchmark-Cluster auditieren?",
                "Worin unterscheiden sich Projekt-Befunde von Benchmark-Analysen?",
            ],
            "short_answer": (
                "Einzelprojekte dienen der tiefgehenden technischen Optimierung einer konkreten Hochschul-Webseite. "
                "Benchmark-Cluster bündeln mehrere Projekte für vergleichende Wettbewerbsanalysen, Ranglisten und Curriculum-Matrizen."
            ),
            "steps": [
                "Nutzen Sie Einzelprojekte, wenn Sie konkrete Seitenbefunde beheben, PDF-Texte optimieren und Handlungsempfehlungen abarbeiten.",
                "Nutzen Sie Benchmark-Cluster, wenn Sie die Marktpositionierung der Fakultät gegenüber Mitbewerbern analysieren möchten.",
                "Legen Sie die betreffenden Einrichtungen zunächst als Einzelprojekte an und fügen Sie diese anschließend dem Cluster hinzu.",
                "Wechseln Sie über die Hauptnavigation bequem zwischen beiden Analyse-Ebenen.",
            ],
            "what_happens_next": (
                "Projektaudits liefern seitengenaue Optimierungsaufgaben für Web-Teams. Benchmark-Cluster verdichten diese Ergebnisse "
                "zu strategischen Führungsberichten und vergleichenden Kriterien-Diagrammen.",
            ),
            "important_notes": [
                "Benchmark-Cluster bauen auf Einzelprojekten auf; ein Cluster kann ohne Mitglieder nicht existieren.",
                "Score-Verbesserungen in einem Einzelprojekt fließen bei Neuberechnungen direkt in die Benchmark-Ranglisten ein.",
                "Das Löschen eines Clusters lässt alle Einzelprojekte und deren Audits vollkommen unberührt.",
            ],
        },'''

new_vs = '''        "de": {
            "title": "Benchmark-Cluster versus Einzelprojekte",
            "intents": [
                "Benchmark-Cluster vs Einzelprojekt",
                "Wann Benchmarks nutzen",
                "Einzelaudit vs Peer-Cluster",
                "Unterschied Projekt und Benchmark",
            ],
            "keywords": [
                "Benchmark vs Projekt",
                "Einzelprojekt",
                "Vergleichscluster",
                "Audit-Umfang",
                "Wettbewerbspositionierung",
                "Anwendungsfall",
            ],
            "prompts": [
                "Sollte ich eine Webseite als Einzelprojekt oder in einem Benchmark-Cluster auditieren?",
                "Worin unterscheiden sich Projekt-Befunde von Benchmark-Analysen?",
            ],
            "short_answer": (
                "Einzelprojekte dienen der tiefgehenden technischen und inhaltlichen Optimierung einer konkreten Hochschul- oder Fakultäts-Webseite. "
                "Benchmark-Cluster bündeln dagegen mehrere Projekte, um strategische Wettbewerbsanalysen, relative Rankings und vergleichende "
                "Curriculum-Matrizen für Entscheidungsträger bereitzustellen."
            ),
            "steps": [
                "Nutzen Sie Einzelprojekte, wenn Sie konkrete Seitenbefunde beheben, PDF-Texte optimieren und Handlungsempfehlungen abarbeiten.",
                "Nutzen Sie Benchmark-Cluster, wenn Sie die Marktpositionierung der Fakultät gegenüber Mitbewerbern analysieren möchten.",
                "Legen Sie die betreffenden Einrichtungen zunächst als Einzelprojekte an und fügen Sie diese anschließend dem Cluster hinzu.",
                "Wechseln Sie über die Hauptnavigation bequem zwischen der Projektoptimierung und der Benchmark-Ebene.",
            ],
            "what_happens_next": (
                "Projektaudits liefern seitengenaue Optimierungsaufgaben für Web-Teams. Benchmark-Cluster verdichten diese Ergebnisse "
                "zu strategischen Führungsberichten, Kriterien-Diagrammen und Bestenlisten für Gremiensitzungen.",
            ),
            "important_notes": [
                "Benchmark-Cluster bauen auf Einzelprojekten auf; ein Cluster kann ohne Mitglieder nicht existieren.",
                "Score-Verbesserungen in einem Einzelprojekt fließen bei Neuberechnungen direkt in die Benchmark-Ranglisten ein.",
                "Das Löschen eines Clusters lässt alle Einzelprojekte und deren Audits vollkommen unberührt.",
                "Beide Ebenen ergänzen sich: Projekte optimieren Inhalte, Benchmarks belegen die Wettbewerbsposition.",
            ],
        },'''

pairs = [
    (old_remove, new_remove),
    (old_scope, new_scope),
    (old_trigger, new_trigger),
    (old_rankings, new_rankings),
    (old_matches, new_matches),
    (old_settings, new_settings),
    (old_delete, new_delete),
    (old_vs, new_vs),
]

for idx, (old, new) in enumerate(pairs, 1):
    assert old in text, f"Pair {idx} not found in text"
    text = text.replace(old, new)

with open("scratch/gen_reports_benchmarks.py", "w", encoding="utf-8") as f:
    f.write(text)

print(f"Updated all {len(pairs)} remaining topics successfully.")
