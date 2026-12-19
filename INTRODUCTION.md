# Einführung in Crucible

Crucible soll aus ausgeführten Tests nachvollziehbare Belege für Akzeptanzkriterien machen. Foundry orchestriert den Build; Crucible verantwortet die Testausführung und -auswertung.

![Geplanter Crucible-Ablauf](docs/overview.svg)

## Erste Schritte

1. Lies die [Vision](specs/01-vision-und-abgrenzung.md) und die Grenzen zu Foundry, Slipway und Aegis.
2. Studiere in den [Anforderungen](specs/02-anforderungen.md) die vier Stufen, synthetische Daten und die Regeln für Kriterien-Belege und Quarantäne.
3. Der [Schnittstellenentwurf](specs/03-schnittstellen-und-ereignisse.md) erklärt Konfiguration, Ergebnisse und Ereignisse; der [Umsetzungsplan](specs/04-architektur-und-plan.md) zeigt Meilensteine und Abhängigkeiten.

Derzeit gibt es nur Specs, keine Installation oder ausführbare CLI. Beispiele wie `crucible run --stage e2e` beschreiben geplantes Verhalten.

## Lokale Testdaten

Es gibt noch keinen lauffähigen Test-Runner und keine erzeugten lokalen
Testdaten. Die geplanten synthetischen Teststufen sind in
[docs/local-demo.md](docs/local-demo.md) abgegrenzt.

## Engineering-Leitfaden und Agenten

- [Engineering- und Spezifikationsleitfaden](docs/engineering-guide.md)
- [Agent-Anweisungen](AGENTS.md)
- [Skills](.agents/skills/) und [Agents](.agents/agents/)
