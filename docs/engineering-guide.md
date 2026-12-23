# Crucible: Engineering- und Spezifikationsleitfaden

## Zweck und aktueller Stand

Crucible ist ein Kommandozeilen-Werkzeug in Python (`src/crucible/`) mit Tests und Demo. Die Specs beschreiben ein weiter gefasstes Zielbild. Was davon fehlt oder bewusst anders gelöst ist, steht im [README unter Grenzen](../README.md#grenzen).

## Regeln für den Code

- Python 3.12, so wenig Abhängigkeiten wie möglich. Fertige Werkzeuge aufrufen, nicht nachbauen.
- Neues Verhalten zuerst als Test. `pytest` und `python demo/run_demo.py` müssen grün sein.
- Fehlt ein Beleg, ist das Ergebnis „nicht belegt“, nie „in Ordnung“.
- Fremde Eingaben nie durch eine Shell geben, Geheimnisse und Personendaten nie ausgeben.
- Neue oder geänderte Ereignisse brauchen Schema und Fixture in `sdlc-contracts`.

## Verbindliche Dokumente

Die vier Dateien in [`specs/`](../specs/) sind gemeinsam zu lesen:

1. [Vision und Abgrenzung](../specs/01-vision-und-abgrenzung.md) legt Verantwortungsbereich und Nicht-Ziele fest.
2. [Anforderungen](../specs/02-anforderungen.md) beschreibt erwartete Test- und Umgebungsfunktionen.
3. [Schnittstellen und Ereignisse](../specs/03-schnittstellen-und-ereignisse.md) definiert Austauschformate.
4. [Architektur und Plan](../specs/04-architektur-und-plan.md) beschreibt den Zielentwurf und offene Schritte.

Bei Abweichungen gilt nicht dieser Leitfaden als Ersatzentscheidung; Widersprüche sind sichtbar zu dokumentieren.

## Änderungsablauf

1. Vor Änderungen alle vier Spezifikationen und die [Projektübersicht](overview.svg) prüfen.
2. Betroffene Testarten, Datenflüsse, Umgebungen und Anforderungen benennen; bestehende IDs erhalten.
3. Verträge und Architektur mitführen, wenn Testergebnisse oder Testdaten andere Komponenten erreichen.
4. Fiktive Fixtures, ausführbare Runner, Testkonten und CI-Verhalten nicht als vorhanden darstellen.
5. Links prüfen, `pytest`, `python demo/run_demo.py` und `git diff --check` ausführen.

## Abgrenzung

Die [Demo](local-demo.md) zeigt, was lokal läuft. Änderungen an gemeinsam genutzten Event- oder Datenverträgen müssen mit den zuständigen Komponenten abgestimmt werden; Crucible soll nicht deren Besitz übernehmen.

## Git-Historie und Pull Requests

Für freigegebene Historienbereinigungen gilt die lokale
[Checkliste](../.agents/skills/git-historienbereinigung/SKILL.md): Zugangsdaten zuerst
sperren oder rotieren, Referenzen und Sicherungen prüfen und GitHub-PR-Refs gesondert behandeln.
