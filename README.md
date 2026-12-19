# Crucible – Testausführung, Testumgebungen und Testdaten

> **Status: Entwurf.** Die Specs warten auf Freigabe; dieses Repository enthält noch keinen Code. Crucible ist Phase 6 der SDLC-Kette.

> **Lokale Testkonten:** Nicht anwendbar, da es noch keine ausfuehrbare Anwendung
> gibt. Es gibt keine Login-Seite und daher keinen authentifizierten UI-Screenshot;
> synthetische Laufzeitdaten kommen mit der geplanten Testausfuehrung.
> [Lokaler Testdaten- und Funktionsumfang](docs/local-demo.md).

Crucible soll reproduzierbare Teststufen mit kurzlebigen Umgebungen und synthetischen Daten ausführen. Es führt Testergebnisse zu Kriterien-Belegen zusammen und erkennt Flaky-Tests; quarantänierte Tests zählen nicht als Beleg.

![Geplanter Crucible-Ablauf](docs/overview.svg)

## Geplanter Umfang

- `unit`, `service`, `contract` und `e2e` ausführen und Ergebnisse aus JUnit-XML auswerten.
- Testumgebungen isolieren, Testdaten auf personenbezogene Daten prüfen und Quarantäne befristen.
- `test.completed` und Kriterien-Belege für Nachweis, Prüfstand und Deploy-Richtlinie bereitstellen.

Geplant sind Python 3.12, FastAPI und PostgreSQL 17 sowie Testcontainers und Docker Compose. `crucible run --stage e2e` ist ein **geplanter**, hier noch nicht verfügbarer Befehl. Die Übernahme des bestehenden Test-Workflows steht im [Umsetzungsplan](specs/04-architektur-und-plan.md).

## Einstieg und Dokumentation

- [Einführung und Onboarding](INTRODUCTION.md)
- [Vision und Abgrenzung](specs/01-vision-und-abgrenzung.md)
- [Anforderungen und Akzeptanzkriterien](specs/02-anforderungen.md)
- [Schnittstellen und Ereignisse](specs/03-schnittstellen-und-ereignisse.md)
- [Architektur und Umsetzungsplan](specs/04-architektur-und-plan.md)

## Engineering-Leitfaden und Agenten

- [Engineering- und Spezifikationsleitfaden](docs/engineering-guide.md)
- [Agent-Anweisungen](AGENTS.md)
- [Skills](.agents/skills/) und [Agents](.agents/agents/)
