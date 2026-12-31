---
name: crucible-testdaten
description: "Erkennung personenbezogener Testdaten in Crucible anpassen – pii-scan meldet zu viel oder zu wenig, neue Datenart, neue Ausnahme."
---

# Testdaten prüfen

- Regeln und erlaubte Beispielwerte stehen in `src/crucible/pii.py`.
- Beispieldaten nur mit reservierten Domains (`example.com`) und den Muster-IBANs aus `SAMPLE_IBANS`.
- Vom Benutzer genannte Dateien werden immer gelesen, auch in sonst übersprungenen Ordnern.
- Wurde keine Datei gelesen, endet der Befehl mit Exit-Code 2.
- Eine Fehlmeldung behebst du über eine engere Regel (Prüfziffer, Wortgrenze), nicht über einen ausgeschlossenen Ordner.

Fertig, wenn der gemeldete Text und ein ähnlicher echter Treffer beide als Zeile in `test_pii_rules` stehen.
