# Crucible – Testausführung und Testbelege

> **Grüne Tests reichen nicht: Crucible zeigt, welche Akzeptanzkriterien wirklich belegt sind.**

Ein Kriterium ist erst belegt, wenn ein Test es nennt und im ersten Versuch grün war. Wackelige, übersprungene und fehlende Tests zählen nicht. Crucible liest JUnit-XML und passt damit zu fast jedem Testwerkzeug.

Status: **erste Version (0.1.0)**, Kommandozeile und GitHub Action, noch ohne Einsatz in einem fremden Team · Phase 6 der SDLC-Kette · MIT

## So sieht es aus

![Crucible-Demo: Der Testlauf ist grün, aber nur ein Kriterium ist belegt](docs/screenshots/demo.png)

**Was du siehst:** Der Testlauf ist grün, belegt ist trotzdem nur `AK-1`. `AK-2` bestand erst im zweiten Versuch, `AK-3` wurde übersprungen, und für `AK-4` gibt es keinen Test. Alle Daten sind erfunden.

## In zwei Minuten ausprobieren

Braucht Python 3.12 oder neuer. Kein Server, kein Konto.

```bash
git clone https://github.com/Arnold1307/Crucible.git && cd Crucible
pip install -e ".[test]"
python demo/run_demo.py     # erfundene Daten, Ergebnis in out/demo
```

Im eigenen Repo:

```bash
crucible evidence build/test-results --spec docs/spec.md
```

## Befehle

| Befehl | Zweck |
|---|---|
| `crucible run --stage unit\|service\|contract\|e2e` | Stufe aus `crucible.toml` ausführen, Fehlschläge einmal wiederholen |
| `crucible evidence <junit…> --spec …` | vorhandene Ergebnisse gegen die Kriterien halten |
| `crucible pii-scan <pfade…>` | echte E-Mails, IBANs und Telefonnummern in Testdaten finden |
| `crucible smoke --target …` | Dienst nach dem Deploy ansprechen |

`run` bewertet eine Stufe und bleibt grün, wenn ein Kriterium dort keinen Beleg hat, denn der kann aus einer anderen Stufe kommen. Kritische Lücken nennt es als Hinweis. Mit `--require critical` oder `--require all` wird die Stufe rot. `evidence` prüft alle übergebenen Ergebnisse zusammen und verlangt von sich aus die kritischen Kriterien.

Exit-Codes: `0` in Ordnung, `1` Befund, `2` Fehler im Aufruf oder in einer Datei.

Crucible schreibt Ereignisse nach `sdlc-event/v1` in eine Datei (`--events`). Prüfen und zustellen übernimmt `sdlc-events` aus [sdlc-contracts](https://github.com/Arnold1307/sdlc-contracts).

## In GitHub Actions

```yaml
permissions: { contents: read }
steps:
  - uses: actions/checkout@v7
  - uses: Arnold1307/Crucible@main     # für den Betrieb auf einen Commit festlegen
    with:
      args: pii-scan fixtures
```

## Grenzen

- Der Bezug ist ein Verweis wie `[AK-1]` im Testnamen. Ob der Test das Kriterium inhaltlich prüft, entscheidet ein Mensch.
- `SPEC-9#AK-1` zählt nur für die Spec mit `ref: SPEC-9` im Frontmatter. Ein `AK-1` ohne Spec-Kennung zählt weiter für jede Spec, obwohl [Trailer v1](https://github.com/Arnold1307/sdlc-contracts/blob/main/docs/trailer-v1.md) die volle Form verlangt. Hat die Spec kein `ref`, zählt nur die Nummer.
- Kein Ergebnisdienst und keine Testumgebungen auf Abruf, anders als in den Specs. Ergebnisse sind Dateien.
- `pii-scan` arbeitet mit Mustern. Namen und Adressen erkennt er nicht. In Ordnern überspringt er Build-Verzeichnisse wie `out/`; einzeln genannte Dateien liest er immer. Ohne geprüfte Datei endet er mit `2`.

## Mitwirken und Sicherheit

- **`main` ist geschützt.** Nur der Inhaber `Arnold1307` kann dort pushen oder Pull Requests mergen. Force-Push und Löschen von `main` sind für alle gesperrt.
- **Änderungen von anderen** laufen über einen eigenen Branch oder Fork und einen Pull Request. Zuständig für das Review ist laut [CODEOWNERS](.github/CODEOWNERS) der Inhaber.
- **Keine Geheimnisse ins Repo.** `.env`-Dateien und private Schlüssel sind per `.gitignore` ausgeschlossen; Secret Scanning mit Push Protection ist eingeschaltet.
- **Sicherheitslücken** bitte vertraulich melden: [SECURITY.md](SECURITY.md).

## Mehr

- [Einführung](INTRODUCTION.md) und [Demo im Detail](docs/local-demo.md)
- [Engineering-Leitfaden](docs/engineering-guide.md) und [Agent-Anweisungen](AGENTS.md)
- [Zielbild als Grafik](docs/overview.svg). Es zeigt mehr, als heute umgesetzt ist.
- Specs: [01](specs/01-vision-und-abgrenzung.md), [02](specs/02-anforderungen.md), [03](specs/03-schnittstellen-und-ereignisse.md), [04](specs/04-architektur-und-plan.md). Sie beschreiben das Ziel; bei Abweichungen gilt der Code und der Abschnitt „Grenzen“.
- Alle Werkzeuge zusammen: `python chain-demo/run.py` in [sdlc-plattform](https://github.com/Arnold1307/sdlc-plattform)
