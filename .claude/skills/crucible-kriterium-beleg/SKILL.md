---
name: crucible-kriterium-beleg
description: "Akzeptanzkriterien und Testbelege in Crucible – Zuordnung von AK-n zu Tests, Status eines Kriteriums, JUnit-Auswertung, Bericht für Slipway."
---

# Kriterium und Beleg

Ein Kriterium ist nur **belegt**, wenn ein Test, der es im Namen nennt, wirklich lief und grün war.

- Erkennung und Status stehen in `src/crucible/criteria.py`, das Einlesen von JUnit-XML in `src/crucible/results.py`.
- Ein roter Test widerlegt das Kriterium, auch wenn andere Tests dazu grün sind.
- Rot und danach grün heißt „nur flaky“. Übersprungen heißt „nicht ausgeführt“. Beides ist kein Beleg.
- Tests in Quarantäne belegen nichts.
- Ergebnisdateien eines älteren Laufs zählen nicht (`since`).

Vorgehen: Erst den Fall als Test mit kleiner JUnit-Datei schreiben, dann den Status ändern. Ändert sich ein Statusname, prüfe `src/crucible/reporting.py` und den Leser in Slipway (`src/slipway/policy.py` im Nachbar-Repo).

Fertig, wenn jeder Status mindestens einen Test hat und ein fehlendes kritisches Kriterium weiter Exit-Code 1 ergibt.
