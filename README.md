# Crucible – Testausführung, Testumgebungen und Testdaten

> **Name:** Schmelztiegel und Feuerprobe: hier muss jedes Artefakt bestehen. (Arbeitstitel bis 12.12.2026: Testfeld)

> Status: **Entwurf** (Specs zur Freigabe, kein Code) · Phase 6 der SDLC-Kette · Angelegt 12.12.2026 · Herkunft: WS-21, WS-09 (Kriterien-Belege) · Entscheidung: `sdlc-plattform/adr/ADR-005-phasenprojekte.md`

## In einfachen Worten

Crucible legt fest, **wo, womit und gegen was** getestet wird, und macht aus Testergebnissen Belege: Welche Akzeptanzkriterien sind durch einen ausgeführten, grünen Test belegt? Crucible stellt frische Testumgebungen für jeden Lauf bereit, liefert synthetische Testdaten ohne echte Personen und erkennt wackelnde (flaky) Tests, bevor sie das Vertrauen in die Pipeline zerstören.

**Beispiel:** Die Foundry ruft `crucible run --stage e2e`. Crucible startet den Compose-Stack mit frischen Volumes und den synthetischen Seeds „shop-basis“, führt die Playwright-Tests aus, liest die JUnit-Ergebnisse und erkennt `[AK-2]` im Testnamen. Es meldet `test.completed` mit „AK-2: belegt“. Ein Test, der im selben Commit einmal grün und einmal rot war, landet mit Ablaufdatum in der Quarantäne und zählt nicht als Beleg.

## Was Crucible macht und was nicht

| Macht | Macht nicht |
|---|---|
| Teststufen `unit`, `service`, `contract`, `e2e` je Repo definieren und ausführen | Build, Images, Pipeline-Reihenfolge (Foundry) |
| Ephemere Testumgebungen (Testcontainers, Compose je Lauf) | Deploy-Umgebungen `dev`/`staging`/`production` (Slipway) |
| Synthetische Testdaten (Seeds, Generatoren), PII-Prüfung von Fixtures | Echte Produktionsdaten kopieren oder maskieren |
| Ergebnisse sammeln, Kriterien-Belege (`criterion_id` → Test → Status), `test.completed` | Code-Review (Prüfstand liest die Belege nur) |
| Flaky-Erkennung, Quarantäne als Code mit Ablauf | Last- und Performance-Programm (nur Smoke, siehe 01) |
| Testverlauf und Dashboard | Sicherheitstests (Aegis, auch DAST) |

## Stellung in der Kette

```
Foundry ──crucible run --stage …──► Crucible ──test.completed──► company-mcp (Nachweis), Slipway (Deploy-Richtlinie)
                                              └─ Kriterien-Belege ──► Prüfstand (WS-09), ACTOR (Anzeige)
```

## Specs

| Datei | Inhalt |
|---|---|
| [specs/01-vision-und-abgrenzung.md](specs/01-vision-und-abgrenzung.md) | Problem, Ziel, Abgrenzung, Recherche |
| [specs/02-anforderungen.md](specs/02-anforderungen.md) | Anforderungen und Akzeptanzkriterien |
| [specs/03-schnittstellen-und-ereignisse.md](specs/03-schnittstellen-und-ereignisse.md) | CLI, API, Ergebnisformat, Ereignisse |
| [specs/04-architektur-und-plan.md](specs/04-architektur-und-plan.md) | Aufbau, Werkzeuge, Meilensteine, Risiken |

## Geplanter Stack

Python 3.12 (CLI `crucible`), FastAPI + PostgreSQL 17 für den Ergebnisverlauf, Grafana-Dashboard (über Sentinel), Testcontainers und Docker Compose für Umgebungen.

## Stand

Nur Specs. Übernimmt in M1 `sdlc-plattform/.github/workflows/test-stages.yml` und das Sendeskript für `test.completed`.
