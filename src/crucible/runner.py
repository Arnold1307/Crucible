"""Eine Teststufe ausführen und ehrlich bewerten."""

import subprocess
import time
import tomllib
import uuid
from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from crucible import criteria as crit
from crucible import quarantine, results

STAGES = ("unit", "service", "contract", "e2e")


@dataclass(frozen=True)
class Stage:
    name: str
    command: str
    results: str
    retries: int = 0


def load(path: Path) -> dict[str, Stage]:
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    stages = {}
    for name, item in data.get("stages", {}).items():
        if name not in STAGES:
            raise ValueError(f"{path}: Stufe {name} gibt es nicht, möglich sind {', '.join(STAGES)}")
        try:
            stages[name] = Stage(name, **item)
        except TypeError as error:
            raise ValueError(f"{path}: Stufe {name}: {error}") from error
        if not 0 <= stages[name].retries <= 2:
            raise ValueError(f"{path}: Stufe {name}: retries darf 0 bis 2 sein")
    return stages


def shell(command: str, cwd: Path) -> int:
    return subprocess.run(command, cwd=cwd, shell=True).returncode


def run(stage: Stage, root: Path, spec: list[crit.Criterion], today: date,
        execute: Callable[[str, Path], int] = shell, ref: str | None = None, required: str | None = None) -> dict:
    entries = quarantine.load(root / quarantine.FILE)
    problems = quarantine.problems(entries, today)
    started, attempts = time.monotonic(), []
    for _ in range(stage.retries + 1):
        begin = time.time()
        code = execute(stage.command, root)
        attempts.append(results.read(results.files([root / stage.results], since=begin))
                        if (root / stage.results).exists() else [])
        if code == 0:
            break
    tests = results.merge(attempts)
    held = {t.id for t in tests if any(e.matches(t.id) for e in entries)}
    failed = [t for t in tests if t.status == "failed" and t.id not in held]
    if not tests:
        problems.append(f"Keine Testergebnisse in {stage.results}. Ein leerer Lauf ist kein grüner Lauf.")
    elif code != 0 and not any(t.status == "failed" for t in attempts[-1]):
        problems.append(f"Befehl endete mit Exit-Code {code}, meldet aber keinen roten Test")
    return summarize(stage.name, tests, held, spec, problems, failed, time.monotonic() - started, ref, required)


def summarize(stage: str, tests, held, spec, problems, failed, duration: float, ref=None, required=None) -> dict:
    found = [{
        "id": e.criterion.id, "status": e.status, "critical": e.criterion.critical,
        "evidence": [{"test": t.id, "status": "skipped" if t.id in held else t.status} for t in e.tests],
    } for e in crit.evaluate(tests, spec, held, ref)]
    if required and (gaps := crit.unproven(found, required)):
        problems = [*problems, f"ohne Beleg: {', '.join(gaps)}"]
    count = Counter("quarantined" if t.id in held else t.status for t in tests)
    return {
        "test_run_id": str(uuid.uuid4()), "stage": stage,
        "status": "failed" if failed or problems else "passed",
        "counts": {name: count[name] for name in ("passed", "failed", "skipped", "flaky", "quarantined")},
        "duration_s": round(duration, 1), "problems": problems,
        "failed": [{"test": t.id, "message": t.message} for t in failed],
        "flaky": [t.id for t in tests if t.status == "flaky"],
        "criteria": found,
    }
