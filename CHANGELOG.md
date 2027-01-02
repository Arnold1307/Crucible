# Changelog

## [Unreleased]

### Hinzugefügt

- Erste Version 0.1.0: Kommandozeile `crucible`, GitHub Action, Tests und Demo.
- `--require critical|all` für `run` und `evidence`: welche Kriterien einen Beleg brauchen. `run` nennt kritische Lücken auch ohne die Option.

### Behoben

- Ein Test zu `SPEC-9#AK-1` belegt nicht mehr das `AK-1` einer anderen Spec, wenn deren Frontmatter ein `ref` nennt.
- `evidence` endet mit Exit-Code 2, wenn kein einziges Testergebnis gefunden wurde. Bisher kam ohne kritisches Kriterium Exit-Code 0.
- `pii-scan` liest ausdrücklich genannte Dateien immer, auch unter `out/` oder `build/` und mit anderer Endung. Bisher wurden sie still übersprungen.
- `pii-scan` endet mit Exit-Code 2, wenn ein Pfad fehlt oder keine Datei geprüft wurde. Bisher kam „0 Treffer“ mit Exit-Code 0.
