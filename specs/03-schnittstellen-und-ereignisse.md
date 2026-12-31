# Crucible 03: CLI, API, Ergebnisformat und Ereignisse

> Umsetzungsstand 22.12.2026: Diese Spec beschreibt das Zielbild. Version 0.1.0 setzt einen Teil davon als Kommandozeile um, siehe [README](../README.md#grenzen).

Status: Entwurf · 12.12.2026

## CLI

| Befehl | Zweck | Aufrufer |
|---|---|---|
| `crucible run --stage <unit\|service\|contract\|e2e> --results <ordner>` | Stufe ausführen, Belege berechnen, `test.completed` senden | Foundry, lokal |
| `crucible env up\|down [--digests out/report.json]` | ephemere E2E-Umgebung | `run --stage e2e`, lokal |
| `crucible pii-scan [pfade]` | PII-Prüfung | Stufe `unit` |
| `crucible smoke --target <url> --service <name>` | Smoke nach Deploy | Slipway |
| `crucible doctor` | Umgebungsabhängigkeiten finden | lokal, Foundry `prepare` |
| `crucible quarantine add\|list\|expire` | Quarantäne-Datei pflegen | DEV |

## `crucible.toml` (Beispiel)

```toml
[stages.unit]
command = "mvn -B -q test -Dgroups=!integration"
results = "backend/target/surefire-reports"
network = false
[stages.service]
command = "mvn -B -q verify -DskipUnitTests"
results = "backend/target/failsafe-reports"
[stages.contract]
command = "mvn -B -q -pl contract-tests verify"
results = "contract-tests/target/surefire-reports"
[stages.e2e]
command = "npx playwright test"
results = "frontend/test-results/junit"
environment = "compose"
seeds = ["testdata/speclab-basis"]
[criteria]
patterns = ["\\[AK-(\\d+)\\]", "@Tag\\(\"AK-(\\d+)\"\\)"]
```

## Ergebnisformat `summary.json` (je Stufe, an Foundry)

```json
{ "test_run_id": "…", "stage": "e2e", "status": "passed",
  "counts": { "passed": 41, "failed": 0, "skipped": 2, "quarantined": 1 },
  "duration_s": 212, "environment": "ci",
  "criteria": [ { "id": "AK-2", "status": "belegt", "critical": true,
                  "evidence": [ { "test": "StornoE2E › [AK-2] storniert vor Versand", "status": "passed" } ] } ] }
```

**Zwei Ebenen von Status.** Im Ereignis steht je Test der Vertragsstatus (`passed`/`failed`/`skipped`/`flaky`). Die zusammengefasste Sicht je Kriterium (`belegt`, `fehlgeschlagen`, `nicht_ausgeführt`, `nur_flaky`) gibt es nur in `summary.json` und in der Crucible-API. Abbildung: mindestens ein `passed` → `belegt`; sonst mindestens ein `failed` → `fehlgeschlagen`; sonst nur `flaky` → `nur_flaky`; sonst `nicht_ausgeführt`.

## REST-API Ergebnisdienst

| Methode und Pfad | Zweck | App-Rolle |
|---|---|---|
| `POST /api/v1/runs` | Lauf mit Ergebnissen hochladen (CLI) | `tests.write` |
| `GET /api/v1/criteria?spec_ref=&commit=` | Kriterien-Belege für Prüfstand und ACTOR | `tests.read` |
| `GET /api/v1/gates?digest=` | Status je Stufe für einen Digest (Slipway) | `tests.read` |
| `GET /api/v1/flaky?repo=` | Flaky-Liste | `tests.read` |

## Ereignisse

| Typ | Richtung | Payload |
|---|---|---|
| `test.completed` | produziert (besteht, Absender wechselt von sdlc-plattform zu Crucible) | **vorhandenes Schema bleibt führend:** `repo`, `commit`, `stage`, `counts {passed, failed, skipped}`, `duration_seconds`, `criteria_evidence[] {criterion_id, test, status}` mit Status aus dem Vertrag (`passed`, `failed`, `skipped`, `flaky`). company-mcp wertet diese Werte bereits aus (`EvidenceBuilder`, Lücken `CRITERION_WITHOUT_EVIDENCE`, `E2E_NOT_PASSED`). Additiv in sdlc-contracts 2.2.0: `test_run_id`, `artifact_digest`, `counts.quarantined`. Quarantänierte Tests melden `skipped`, nie `passed`. |
| `test.flaky_detected` | produziert (neu) | `repo`, `test`, `commit`, `flaky_rate_30d`, `suggested_until` |
| `build.completed` | konsumiert (Feed, optional) | verknüpft `test_run_id` mit Digest, falls die CLI ohne `report.json` lief |

## Änderungen bei Nachbarn

- **Prüfstand:** `spec_coverage.py` fragt bei vorhandenem Crucible die Belege über `GET /criteria` ab, statt Testdateien selbst zu durchsuchen; das Durchsuchen bleibt als Rückfall ohne Crucible (Status `nur_erwähnt`).
- **company-mcp:** keine Änderung an der Auswertung nötig; sie nutzt schon `criteria_evidence[].status` und zählt nur `passed` als Beleg. Damit erzeugt ein Kriterium, das nur durch `flaky`-Tests gedeckt ist, bereits heute `CRITERION_WITHOUT_EVIDENCE`.
- **sdlc-contracts:** Payload-Schema `test.completed` erweitern, neues `test.flaky_detected`.
- **ACTOR:** zeigt Kriterientabelle der Aufgabe (WS-09 A-7) aus `GET /criteria`.
- **Slipway:** fragt `GET /gates?digest=` und ruft `crucible smoke`.
