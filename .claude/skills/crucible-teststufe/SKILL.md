---
name: crucible-teststufe
description: "Teststufe, Wiederholung oder Quarantäne in Crucible ändern – crucible.toml, runner.py, crucible-quarantine.yaml, flaky Tests."
---

# Teststufe und Quarantäne

1. Stufen stehen in `STAGES` in `src/crucible/runner.py`. Eine neue Stufe betrifft auch das Ereignisschema in sdlc-contracts und die Stufen in Slipway (`src/slipway/environment.py`); erst dort klären, dann hier ändern.
2. Tippfehler in der Konfiguration sind Fehler. Neue Schlüssel in die Prüfung unbekannter Schlüssel aufnehmen und testen.
3. Ein Lauf ohne Testergebnisse ist nicht grün. Exit-Code ungleich 0 ohne roten Test ist ein Problem und wird gemeldet.
4. Eine Wiederholung macht einen Test höchstens „flaky“, nie rückwirkend grün.
5. Quarantäne (`src/crucible/quarantine.py`) braucht Test, Grund, Person und Ende. Die Höchstdauer steht in `MAX_DAYS`; abgelaufen ist rot.

Fertig, wenn abgestürzter, leerer und flaky Lauf je einen Test haben und die Demo weiter durchläuft.
