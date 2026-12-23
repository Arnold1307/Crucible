"""Sucht echte personenbezogene Daten in Testdaten: E-Mail, IBAN, Telefon. Namen erkennt es nicht."""

import re
from dataclasses import dataclass
from pathlib import Path

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@([A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,})\b")
IBAN = re.compile(r"\b[A-Z]{2}\d{2}(?: ?[A-Z0-9]{4}){3,7}(?: ?[A-Z0-9]{1,3})?\b")
PHONE = re.compile(r"(?<![\w.+-])(?:\+|00)[1-9]\d{0,2}[ /-]?\(?\d{2,5}\)?[ /-]?\d{3,}(?:[ -]?\d{2,})*(?![\w.])")
RESERVED = {"example", "test", "invalid", "localhost", "local"}
RESERVED_DOMAINS = {"example.com", "example.org", "example.net"}
SAMPLE_IBANS = {"DE89370400440532013000", "GB82WEST12345698765432"}
SKIP = {".git", "node_modules", "target", "dist", "build", "out", ".venv", "__pycache__"}
SUFFIXES = {".json", ".jsonl", ".yaml", ".yml", ".csv", ".tsv", ".sql", ".xml", ".txt", ".md", ".properties"}


@dataclass(frozen=True)
class Hit:
    path: Path
    line: int
    kind: str


def _reserved(domain: str, allowed: set[str]) -> bool:
    domain = domain.lower()
    names = RESERVED_DOMAINS | allowed
    return domain.rsplit(".", 1)[-1] in RESERVED or any(domain == n or domain.endswith("." + n) for n in names)


def _valid_iban(text: str) -> bool:
    value = text.replace(" ", "")
    if value in SAMPLE_IBANS or not 15 <= len(value) <= 34:
        return False
    return int("".join(str(int(char, 36)) for char in value[4:] + value[:4])) % 97 == 1


def scan_text(text: str, allowed: set[str] = frozenset()) -> list[tuple[int, str]]:
    hits = []
    for number, line in enumerate(text.splitlines(), 1):
        if any(not _reserved(match[1], allowed) for match in EMAIL.finditer(line)):
            hits.append((number, "E-Mail"))
        if any(_valid_iban(match[0]) for match in IBAN.finditer(line)):
            hits.append((number, "IBAN"))
        if PHONE.search(line):
            hits.append((number, "Telefon"))
    return hits


def scan(paths: list[Path], allowed: set[str] = frozenset()) -> tuple[list[Hit], int]:
    """Treffer und Zahl der gelesenen Dateien. Ohne die Zahl ist „0 Treffer“ nichts wert."""
    found, count = [], 0
    for root in paths:
        if not root.exists():
            raise FileNotFoundError(f"{root} gibt es nicht")
        # Eine ausdrücklich genannte Datei wird immer gelesen. Die Filter gelten nur beim Durchsuchen von Ordnern.
        for path in sorted(root.rglob("*")) if root.is_dir() else [root]:
            if root.is_dir() and (not path.is_file() or path.suffix.lower() not in SUFFIXES
                                  or SKIP.intersection(path.relative_to(root).parts)):
                continue
            count += 1
            text = path.read_text(encoding="utf-8", errors="replace")
            found += [Hit(path, number, kind) for number, kind in scan_text(text, allowed)]
    return found, count
