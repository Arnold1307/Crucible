# Einstieg in Crucible

Grüne Tests reichen nicht: Crucible zeigt, welche Akzeptanzkriterien wirklich belegt sind.

1. Die Demo starten: `python demo/run_demo.py`. Sie zeigt den guten und den schlechten Fall.
2. Das Werkzeug auf ein eigenes Repo loslassen: `crucible evidence build/test-results --spec docs/spec.md`.
3. Bei Interesse in die CI nehmen, siehe [README](README.md#in-github-actions).

Was Crucible nicht kann, steht im [README unter Grenzen](README.md#grenzen).

## Aufbau

Code in `src/crucible/`, Tests in `tests/`:

- `cli.py`: Belege aus Tests. Exit-Codes: 0 in Ordnung, 1 Befund, 2 Fehler.
- `criteria.py`: Welches Akzeptanzkriterium ist durch einen grünen Test belegt?
- `events.py`: Ereignisse im Umschlag sdlc-event/v1. Werkzeuge schreiben JSON-Zeilen; gesendet wird getrennt.
- `pii.py`: Sucht echte personenbezogene Daten in Testdaten: E-Mail, IBAN, Telefon. Namen erkennt es nicht.
- `quarantine.py`: Quarantäne als Code: befristet, mit Besitzer. Ein Test in Quarantäne belegt nie etwas.
- `reporting.py`: Zusammenfassung als Text und als Ereignis nach dem Vertrag test.completed.
- `results.py`: JUnit-XML lesen. Das Format liefern Maven, Gradle, pytest, Vitest und Playwright.
- `runner.py`: Eine Teststufe ausführen und ehrlich bewerten.
- `smoke.py`: Kurzer Test nach dem Deploy: antwortet der Dienst richtig und schnell genug?

Die [Specs](specs/) beschreiben das Zielbild und sind weiter gefasst als der Code. Regeln für Änderungen stehen im
[Engineering-Leitfaden](docs/engineering-guide.md).
