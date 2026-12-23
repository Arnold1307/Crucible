"""Quarantäne als Code: befristet, mit Besitzer. Ein Test in Quarantäne belegt nie etwas."""

from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

import yaml

FILE = "crucible-quarantine.yaml"
MAX_DAYS = 30


@dataclass(frozen=True)
class Entry:
    test: str
    reason: str
    owner: str
    until: date

    def matches(self, test_id: str) -> bool:
        return self.test == test_id


def load(path: Path) -> list[Entry]:
    if not path.is_file():
        return []
    items = yaml.safe_load(path.read_text(encoding="utf-8")) or []
    try:
        return [Entry(item["test"], item["reason"], item["owner"],
                      item["until"] if isinstance(item["until"], date) else date.fromisoformat(str(item["until"])))
                for item in items]
    except (KeyError, TypeError) as error:
        raise ValueError(f"{path}: jeder Eintrag braucht test, reason, owner und until ({error})") from error


def problems(entries: list[Entry], today: date) -> list[str]:
    found = []
    for entry in entries:
        if entry.until < today:
            found.append(f"Quarantäne abgelaufen am {entry.until}: {entry.test} (Besitzer {entry.owner})")
        elif entry.until > today + timedelta(days=MAX_DAYS):
            found.append(f"Quarantäne länger als {MAX_DAYS} Tage: {entry.test}")
    return found
