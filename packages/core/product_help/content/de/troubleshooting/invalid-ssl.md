---
id: invalid-ssl
version: 1
title: Beheben von TLS- und SSL-Zertifikatsfehlern
locale: de
visibility: authenticated
contexts:
  - project
  - admin
intents:
  - ssl-zertifikatsfehler
  - tls-handshake fehlgeschlagen
  - ungültiges zertifikat
  - https verbindung fehlgeschlagen
keywords:
  - ssl
  - tls
  - zertifikat
  - handshake
  - https
  - sicherheit
suggested_prompts:
  - "Warum schlägt meine Analyse mit einem SSL-Zertifikatsfehler fehl?"
  - "Wie behebe ich TLS-Handshake-Probleme beim Crawlen?"
actions:
  - open_site_fetch_admin
  - contact_support
related_articles:
  - website-blocks-crawler
  - fetch-site
  - contact-support
last_reviewed: 2026-09-05
---

## Short answer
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
Das Ignorieren von Zertifikatsfehlern ist standardmäßig deaktiviert, um Datenintegrität zu sichern. Fehlerhafte SSL-Konfigurationen führen auch bei öffentlichen KI-Systemen zu Abwertungen der institutionellen Vertrauenswürdigkeit.
