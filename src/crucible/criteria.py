"""Welches Akzeptanzkriterium ist durch einen grünen Test belegt?"""

import re
from dataclasses import dataclass

from crucible.results import Test

MENTION = re.compile(r"(?<![A-Za-z0-9])AK[-_ ]?(\d+)(?!\d)", re.IGNORECASE)
HEADING = re.compile(r"^#{2,6}\s+.*?\b(AK-\d+)\b\s*:?\s*(.*)$")
CRITICAL = re.compile(r"\bKritisch\b[\s*:]*(?:ja|true)\b", re.IGNORECASE)
PROVEN = "belegt"


@dataclass(frozen=True)
class Criterion:
    id: str
    critical: bool = False
    title: str = ""


@dataclass(frozen=True)
class Evidence:
    criterion: Criterion
    status: str  # belegt | fehlgeschlagen | nur_flaky | nicht_ausgeführt | ohne_test
    tests: list[Test]


def mentioned(test_id: str) -> set[str]:
    """[AK-3], AK-3 oder ak3_ im Testnamen."""
    return {f"AK-{int(number)}" for number in MENTION.findall(test_id)}


def from_spec(markdown: str) -> list[Criterion]:
    """Kriterien aus Überschriften wie `### AK-1`, kritisch bei `**Kritisch** ja`."""
    result: list[Criterion] = []
    for line in markdown.splitlines():
        if match := HEADING.match(line):
            result.append(Criterion(match[1], False, match[2].strip()))
        elif result and CRITICAL.search(line):
            last = result[-1]
            result[-1] = Criterion(last.id, True, last.title)
    return result


def _status(tests: list[Test], quarantined: set[str]) -> str:
    if not tests:
        return "ohne_test"
    counted = {t.status for t in tests if t.id not in quarantined}
    # Ein roter Test widerlegt das Kriterium, auch wenn ein anderer grün ist.
    if "failed" in counted:
        return "fehlgeschlagen"
    if "passed" in counted:
        return PROVEN
    if "flaky" in counted or any(t.id in quarantined for t in tests):
        return "nur_flaky"
    return "nicht_ausgeführt"


def evaluate(tests: list[Test], criteria: list[Criterion], quarantined: set[str] = frozenset()) -> list[Evidence]:
    by_id: dict[str, list[Test]] = {}
    for test in tests:
        for name in mentioned(test.id):
            by_id.setdefault(name, []).append(test)
    known = {criterion.id for criterion in criteria}
    extra = [] if criteria else [Criterion(name) for name in by_id if name not in known]
    ordered = sorted([*criteria, *extra], key=lambda c: int(c.id[3:]))
    return [Evidence(c, _status(by_id.get(c.id, []), quarantined), by_id.get(c.id, [])) for c in ordered]
