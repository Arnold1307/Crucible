"""JUnit-XML lesen. Das Format liefern Maven, Gradle, pytest, Vitest und Playwright."""

import xml.etree.ElementTree as ET
from collections.abc import Iterable
from dataclasses import dataclass, replace
from pathlib import Path


@dataclass(frozen=True)
class Test:
    __test__ = False  # kein pytest-Testfall

    id: str
    status: str  # passed | failed | skipped | flaky
    duration: float = 0.0
    message: str = ""


def _test(case: ET.Element) -> Test:
    name = " › ".join(part for part in (case.get("classname"), case.get("name")) if part)
    problem = next((n for n in case if n.tag in ("failure", "error")), None)
    if problem is not None:
        status = "failed"
    elif case.find("skipped") is not None:
        status = "skipped"
    elif case.find("flakyFailure") is not None or case.find("flakyError") is not None:
        status = "flaky"  # Surefire mit rerunFailingTestsCount
    else:
        status = "passed"
    message = "" if problem is None else (problem.get("message") or problem.text or "").strip()
    try:
        duration = float((case.get("time") or "0").replace(",", ""))
    except ValueError:
        duration = 0.0
    return Test(name, status, duration, message.splitlines()[0][:300] if message else "")


def files(paths: Iterable[Path], since: float | None = None) -> list[Path]:
    """XML-Dateien aus Dateien und Ordnern. `since` lässt Ergebnisse früherer Läufe aus."""
    found = []
    for path in paths:
        found += sorted(path.rglob("*.xml")) if path.is_dir() else [path]
    return [p for p in found if since is None or p.stat().st_mtime >= since - 1]


def read(paths: Iterable[Path]) -> list[Test]:
    tests = []
    for path in paths:
        try:
            root = ET.parse(path).getroot()
        except ET.ParseError as error:
            raise ValueError(f"{path} ist kein gültiges XML: {error}") from error
        if root.tag in ("testsuite", "testsuites"):
            tests += [_test(case) for case in root.iter("testcase")]
    return tests


def merge(attempts: list[list[Test]]) -> list[Test]:
    """Mehrere Versuche auf demselben Stand: erst rot und dann grün heißt flaky, nicht grün."""
    merged: dict[str, Test] = {}
    for attempt in attempts:
        for test in attempt:
            before = merged.get(test.id)
            if before and {before.status, test.status} in ({"failed", "passed"}, {"flaky", "passed"},
                                                           {"flaky", "failed"}):
                merged[test.id] = replace(test, status="flaky", message=before.message or test.message)
            else:
                merged[test.id] = test
    return list(merged.values())
