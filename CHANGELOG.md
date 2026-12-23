# Changelog

## [Unreleased]

### Hinzugefügt

- Erste Version 0.1.0: Kommandozeile `crucible`, GitHub Action, Tests und Demo.

### Behoben

- `pii-scan` liest ausdrücklich genannte Dateien immer, auch unter `out/` oder `build/` und mit anderer Endung. Bisher wurden sie still übersprungen.
- `pii-scan` endet mit Exit-Code 2, wenn ein Pfad fehlt oder keine Datei geprüft wurde. Bisher kam „0 Treffer“ mit Exit-Code 0.
