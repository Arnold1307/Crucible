# Crucible 04: Architektur und Umsetzungsplan

> Umsetzungsstand 22.12.2026: Diese Spec beschreibt das Zielbild. Version 0.1.0 setzt einen Teil davon als Kommandozeile um, siehe [README](../README.md#grenzen).

Status: Entwurf · 12.12.2026

[Übersicht des geplanten Testflusses](../docs/overview.svg)

## Bauen oder einbinden

| Baustein | Optionen | Entscheidung |
|---|---|---|
| Flaky-Erkennung | Trunk, Mergify Test Insights (SaaS), BuildPulse; flakeradar (pytest) | **Eigenbau schlank** auf JUnit-XML: SaaS-Varianten schicken Testdaten außer Haus und sprechen kein `sdlc-event/v1`; flakeradar nur für pytest |
| Ergebnisablage | Allure TestOps, ReportPortal, eigene Tabelle | eigene PostgreSQL-Tabelle (wenige Felder); ReportPortal als Option, falls Testberichte mit Screenshots gebraucht werden |
| Umgebungen | Testcontainers, Docker Compose, Kubernetes-Namespaces je PR | Testcontainers (`service`) und Compose (`e2e`); Namespaces erst, wenn Slipway Kubernetes einführt |
| Testdaten | Faker, eigene Seeds, Tonic/Synthesized (kommerziell) | Faker mit festem Seed + versionierte Seeds |
| PII-Scan | Microsoft Presidio, eigene Regex | Regex + Erlaubnisliste in M1, Presidio-Erkennung für Namen in M2 |

## Aufbau

```
crucible/
  src/crucible/
    cli.py
    config.py           # crucible.toml
    stages.py           # Ausführung, Netzsperre, Wiederholung
    junit.py            # Parser (Surefire, Vitest, Playwright, pytest)
    criteria.py         # Kriterien-Erkennung und Statusregeln (A-6)
    quarantine.py
    env/compose.py      # env up/down, Projektname je Lauf
    pii.py
    smoke.py
    events.py           # test.completed, test.flaky_detected
  service/              # FastAPI + PostgreSQL (Verlauf, API)
  testdata/             # Erlaubnislisten, Beispielseeds
  .github/workflows/    # Übergangsweise test-stages.yml (aus sdlc-plattform)
```

## Datenmodell Ergebnisdienst

```
run(id, repo, commit, artifact_digest, stage, status, environment, started_at, duration_s)
test_result(run_id, test_id, name, status, duration_ms, attempt)
criterion_evidence(run_id, spec_ref, criterion_id, status, critical)
flaky(repo, test_id, first_seen, last_seen, rate_30d)
```

## Meilensteine

| M | Inhalt | Fertig, wenn |
|---|---|---|
| M0 | Specs frei, Repo, `crucible.toml`-Vorlagen für Java/Node/Python | Vorlage für SpecLab erzeugt |
| M1 | `run` mit JUnit-Parser, Kriterien-Belege, `test.completed`, `pii-scan`, `doctor`; `test-stages.yml` übernommen | AK-1, AK-3, AK-4 grün in SpecLab und Prüfstand |
| M2 | Quarantäne, Wiederholung, Flaky-Erkennung, Ergebnisdienst + API, `env up/down` | AK-2, AK-5, AK-6, AK-7 grün |
| M3 | Prüfstand und ACTOR lesen Belege, Slipway-Smoke, Dashboard, Test Impact Analysis (optional) | Golden Path zeigt Kriterien-Belege aus Crucible |

## Abhängigkeiten

- Foundry M1 (Aufruf, `report.json` mit Digests).
- sdlc-contracts: Schemaerweiterung `test.completed`, neues `test.flaky_detected`.
- Repos: Tests nach Stufen trennen (Hauptaufwand liegt in den Repos, nicht in Crucible).
- WS-17 bleibt Voraussetzung für jede Nutzung echter Daten (bis dahin ausgeschlossen).

## Risiken

| Risiko | Gegenmaßnahme |
|---|---|
| E2E-Laufzeit sprengt CI-Budget | E2E nur auf `main` und vor Release (Foundry `e2e = "main-only"`); Smoke auf PRs |
| Quarantäne wird Dauerablage | Ablauf max. 30 Tage, abgelaufene Einträge brechen den Lauf |
| Kriterien-Tags fehlen in den Repos | Hinweis statt Fehler in M1; ab M3 Pflicht für kritische Kriterien (Nachweis-Lücke) |
| Doppelte Wahrheit mit CI-Berichten | Crucible speichert nur Zähler, Status und Belege; Rohberichte bleiben CI-Artefakte |
