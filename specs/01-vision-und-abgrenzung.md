# Crucible 01: Vision und Abgrenzung

> Umsetzungsstand 22.12.2026: Diese Spec beschreibt das Zielbild. Version 0.1.0 setzt einen Teil davon als Kommandozeile um, siehe [README](../README.md#grenzen).

Status: Entwurf · 12.12.2026 · Löst WS-21 ab (A-1 bis A-7 sind hier aufgegangen); übernimmt die Belegauswertung aus WS-09 A-4

## Problem

1. **Stufen nur auf dem Papier.** `test-stages.yml` existiert seit dem 13.11., lief aber nie; die Repos trennen Unit- und Integrationstests unterschiedlich (Surefire/Failsafe, Vitest, Playwright, pytest).
2. **Umgebungsabhängige Tests.** Die Prüfung vom 13.11. fand Tests, die von einem lokalen OTLP-Collector, festen Pfaden oder der JDK-Version abhängen. In der CI fallen sie anders aus.
3. **Kein Beleg pro Kriterium.** Der Prüfstand sucht Kriterien-IDs im Diff (WS-09), weiß aber nicht, ob der Test lief und grün war. Der Nachweis kennt `CRITERION_WITHOUT_EVIDENCE`, bekommt aber keine Daten aus Testläufen.
4. **Testdaten ungeregelt.** `data-init` legt je Repo Entwicklungsdaten an, Fixtures enthalten Namen und E-Mail-Adressen. Ob es echte Personen sind, prüft niemand (WS-21 A-3, WS-17).
5. **Flaky-Tests unsichtbar.** Studien 2026 zeigen, dass ein großer Teil der wiederholten CI-Läufe auf wackelnde Tests zurückgeht. Ohne Verlauf ist ein roter Lauf nicht von einem echten Fehler zu unterscheiden.

## Ziel

Jede Änderung durchläuft vier getrennte, reproduzierbare Teststufen mit synthetischen Daten in frischen Umgebungen. Das Ergebnis ist ein Ereignis `test.completed` mit Zählern und Kriterien-Belegen, auf das sich Prüfstand, Slipway und Nachweis verlassen können. Flaky-Tests sind bekannt, befristet unter Quarantäne und zählen nie als Beleg für ein kritisches Kriterium.

## Nutzer

| Rolle | Nutzen |
|---|---|
| DEV | eine Konvention für Stufen und Kriterien-Tags, lokale Ausführung wie in CI |
| QA | unabhängiger Testnachweis mit Umgebung und Umfang (Spec 20-rollen) |
| Prüfstand, Slipway, company-mcp | verlässliche Belege und Status je Stufe |
| Plattform | Flaky-Liste, Laufzeiten, Kosten |

## Abgrenzung

| Nachbar | Grenze |
|---|---|
| Foundry | ruft Stufen auf, kennt keine Testinhalte |
| Prüfstand | wertet Kriterien-Belege im Review aus (WS-09 A-5/A-6), führt keine Tests aus und durchsucht keine Ergebnisdateien mehr selbst |
| Slipway | Crucible-Umgebungen sind kurzlebig und gehören dem Testlauf. `staging` gehört Slipway. Smoke-Tests nach einem Deploy definiert Crucible, ausgeführt werden sie von Slipway. |
| Aegis | DAST und Sicherheitstests sind Aegis |
| sdlc-plattform Golden Path | bleibt Vorführung der Kette; Crucible nutzt dessen Compose-Stack als Grundlage der E2E-Umgebung, besitzt ihn aber nicht |
| data-init (je Repo) | lokale Entwicklungsdaten bleiben; Crucible liefert die Regeln (synthetisch, Erlaubnisliste) und prüft sie |

## Recherche: Stand der Praxis

| Praxis / Werkzeug | Erkenntnis | Übernahme |
|---|---|---|
| Testpyramide / Teststufen | getrennte Status je Stufe, schnelle Stufen zuerst | 4 Stufen wie WS-21 |
| Testcontainers, ephemere Umgebungen | „create, use, destroy“ je Lauf; keine geteilten Entwicklerdatenbanken | Ja |
| GitLab Handbook Flaky Tests, Trunk, Mergify Test Insights | Flaky-Erkennung über Verlauf und Wiederholung; Quarantäne mit Besitzer und Ablauf (TTL), nicht dauerhaft | Ja, Quarantäne als Datei im Repo mit TTL |
| flakeradar (pytest) | Quarantäneliste als Textdatei in Versionskontrolle | Ja, Format übernehmen und auf JUnit verallgemeinern |
| Test Impact Analysis | nur betroffene Tests auf PRs; volle Läufe auf `main` | M3, optional |
| DSGVO und Testdaten | pseudonymisierte und maskierte Daten bleiben personenbezogen; synthetische Daten bevorzugen; Art. 32 gilt auch für Testumgebungen | Nur synthetische Daten; PII-Prüfung |
| JUnit XML | gemeinsamer Nenner aller Runner (Surefire, Vitest, Playwright, pytest) | Ja, einziges Eingabeformat |

Quellen: [GitLab – Flaky tests](https://handbook.gitlab.com/handbook/engineering/testing/flaky-tests), [Trunk – Flaky Tests](https://docs.trunk.io/flaky-tests/overview.md), [Harness – Flaky test landscape 2026](https://www.harness.io/blog/flaky-test-tooling-landscape-2026), [radarflake/flakeradar](https://pypi.org/project/radarflake/), [complydog – Produktionsdaten in Testumgebungen](https://complydog.com/blog/production-data-in-test-environments), [PGConf.DE 2025 – Ephemeral environments with PII](https://www.postgresql.eu/events/pgconfde2025/schedule/session/6460-best-practices-for-creating-ephemeral-environments-with-pii-for-postgres).

## Nicht-Ziele

- Kein Lasttest-Programm. Ein Smoke-Test der Antwortzeit im E2E-Lauf genügt; Lasttests (z. B. company-mcp `perf/`) bleiben im Repo des Dienstes.
- Keine dauerhafte gemeinsame Testumgebung mit echten Daten.
- Kein Testmanagement-Werkzeug für manuelle Testfälle (TestRail o. ä.).
