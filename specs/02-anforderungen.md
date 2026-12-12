# Testfeld 02: Anforderungen und Akzeptanzkriterien

Status: Entwurf · 12.12.2026

## Anforderungen

- **A-1 Teststufen.** Verbindlich je Repo: `unit` (ohne Docker, ohne Netz), `service` (Testcontainers), `contract` (gegen `sdlc-contracts`-Fixtures und Payload-Schemas), `e2e` (gegen die ephemere E2E-Umgebung mit dem gebauten Artefakt). Die Zuordnung ist Konfiguration in `testfeld.toml` (Befehl, Ergebnisordner je Stufe).
- **A-2 Isolation der Stufe `unit`.** Testfeld startet `unit` mit gesperrtem Netz (Container ohne Netzwerk oder Umgebungsvariable mit Proxy-Sperre). Ein Test, der Netz braucht, schlägt fehl und wird als „gehört in `service`“ gemeldet.
- **A-3 Ephemere E2E-Umgebung.** `testfeld env up` startet einen Compose-Stack mit frischen Volumes, eindeutigem Projektnamen je Lauf und den Images per Digest aus `out/report.json` (Werkbank). `testfeld env down` entfernt alles, auch bei Abbruch. Grundlage ist `sdlc-plattform/golden-path/compose.yml`; Testfeld hält eine eigene Überlagerung `e2e.override.yml`.
- **A-4 Synthetische Testdaten.** Seeds sind versionierte Dateien (`testdata/<satz>/`) oder Generatoren mit festem Zufalls-Seed. Namen und E-Mail-Adressen stammen aus einer Erlaubnisliste (Domains `example.org`, `beispiel.test`; Namensliste im Repo).
- **A-5 PII-Prüfung.** `testfeld pii-scan` durchsucht Fixtures, Seeds und `data-init`-Ausgaben nach E-Mail-Adressen, IBANs, Telefonnummern und Personennamen außerhalb der Erlaubnisliste und schlägt mit Datei und Zeile fehl. Läuft in der Stufe `unit`.
- **A-6 Kriterien-Belege.** Testfeld liest JUnit-XML aller Stufen und erkennt Kriterien-Verweise nach WS-09 A-2 (JUnit `@Tag("AK-3")`/`@DisplayName("[AK-3] …")`, pytest-Marker `criterion`, Testtitel `[AK-3]` in Vitest/Playwright). Je Kriterium: `belegt` (mindestens ein verweisender Test grün und nicht in Quarantäne), `fehlgeschlagen`, `nicht_ausgeführt`, `nur_flaky`. Die Spec-Zuordnung kommt aus `spec_ref` (Commit-Trailer, siehe Werkbank).
- **A-7 Ereignis `test.completed`.** Je Stufe ein Ereignis mit Repo, Commit, `artifact_digest` (falls vorhanden), Stufe, Zählern (grün/rot/übersprungen/quarantäne), Dauer, Umgebung (`local`, `ci`), `test_run_id` und Kriterien-Belegen. Ersetzt den Sender in `sdlc-plattform/.github/workflows/test-stages.yml`.
- **A-8 Flaky-Erkennung.** Ein Test ist flaky, wenn er auf demselben Commit in einem Lauf grün und in einem anderen rot war, oder wenn eine automatische Wiederholung (max. 2) ihn grün macht. Testfeld meldet `test.flaky_detected` und schlägt einen Quarantäne-Eintrag vor.
- **A-9 Quarantäne als Code.** `testfeld-quarantine.yaml` im Repo: Test-ID, Grund, Besitzer, `until` (max. 30 Tage), Issue-Link. Quarantänierte Tests laufen weiter, ihr Ergebnis bricht den Lauf nicht, zählt aber nie als Beleg. Abgelaufene Einträge brechen den Lauf.
- **A-10 Verlauf.** Der Ergebnisdienst speichert je Lauf Stufen, Testergebnisse (Name, Status, Dauer) und Belege 90 Tage. API für Prüfstand (`GET /criteria?spec_ref=&commit=`) und Rampe (`GET /gates?digest=`), Dashboard für Flaky-Rate und Laufzeiten.
- **A-11 Reproduzierbarkeit.** `testfeld doctor` meldet bekannte Umgebungsabhängigkeiten: Log-Assertions auf globale Ausgabe, absolute Pfade, Zugriffe auf `localhost:4317` (OTLP) ohne Container, fehlende Toolchain-Deklaration.
- **A-12 Smoke-Tests nach Deploy.** Je Dienst ein kleiner Satz `smoke` (Health, ein fachlicher Endpunkt, Antwortzeit unter Schwelle), den Rampe nach dem Deploy aufruft (`testfeld smoke --target <url>`).

## Akzeptanzkriterien

### AK-1
- **Gegeben** ein Repo mit vier konfigurierten Stufen
- **Wenn** die Werkbank-Pipeline läuft
- **Dann** gibt es vier getrennte Status, vier `test.completed`, und ein roter `contract`-Lauf macht den Gesamtlauf rot
- **Kritisch** ja

### AK-2
- **Gegeben** ein kritisches Kriterium AK-2, dessen einziger Test in Quarantäne steht
- **Wenn** Testfeld die Belege berechnet
- **Dann** ist AK-2 `nur_flaky`, nicht `belegt`, und der Nachweis zeigt `CRITERION_WITHOUT_EVIDENCE`
- **Kritisch** ja

### AK-3
- **Gegeben** eine Fixture mit `max.mustermann@firma.de`
- **Wenn** `testfeld pii-scan` läuft
- **Dann** schlägt es mit Datei und Zeile fehl

### AK-4
- **Gegeben** ein Unit-Test, der `http://localhost:4317` aufruft
- **Wenn** die Stufe `unit` läuft
- **Dann** schlägt der Test fehl, und Testfeld meldet „Netzzugriff in unit“

### AK-5
- **Gegeben** zwei E2E-Läufe gleichzeitig auf einer Maschine
- **Wenn** beide `env up` ausführen
- **Dann** laufen zwei getrennte Stacks ohne gemeinsame Volumes, und nach `env down` ist nichts übrig

### AK-6
- **Gegeben** ein Quarantäne-Eintrag mit `until` gestern
- **Wenn** die Stufe läuft
- **Dann** schlägt sie fehl und nennt den abgelaufenen Eintrag

### AK-7
- **Gegeben** ein Test, der beim ersten Versuch rot und bei der Wiederholung grün ist
- **Wenn** der Lauf endet
- **Dann** ist der Lauf grün, der Test wird als flaky gemeldet, und es entsteht ein `test.flaky_detected`
