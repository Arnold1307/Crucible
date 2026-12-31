"""Vorführung: vier Kriterien, aber nur eines ist wirklich belegt."""

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from crucible.cli import main  # noqa: E402

REPO = ROOT / "out/demo/shop"
SPEC = """# Storno
### AK-1 Storno vor Versand
- **Kritisch** ja
### AK-2 Erstattung am selben Tag
- **Kritisch** ja
### AK-3 Bestätigung per E-Mail
### AK-4 Storno-Grund ist Pflicht
"""
FIRST = """<testsuite><testcase classname="Storno" name="[AK-1] storniert vor Versand"/>
<testcase classname="Storno" name="[AK-2] erstattet"><failure message="Zeitüberschreitung"/></testcase>
<testcase classname="Storno" name="[AK-3] schickt Mail"><skipped/></testcase></testsuite>"""
SECOND = FIRST.replace('<failure message="Zeitüberschreitung"/>', "")
FAKE = """import pathlib
r = pathlib.Path('results'); r.mkdir(exist_ok=True)
second = pathlib.Path('.zweiter').exists(); pathlib.Path('.zweiter').touch()
(r / 'junit.xml').write_text(pathlib.Path('b.xml' if second else 'a.xml').read_text('utf-8'), 'utf-8')
raise SystemExit(0 if second else 1)
"""


def run(expected: int, *args) -> None:
    print("\n$ crucible", *args, flush=True)
    code = main([str(arg) for arg in args])
    if code != expected:
        sys.exit(f"Erwartet war Exit-Code {expected}, erhalten {code}")


def writable(remove, path, _):
    """Git legt Objekte schreibgeschützt an, Windows löscht sie sonst nicht."""
    Path(path).chmod(0o700)
    remove(path)


if (ROOT / "out/demo").exists():
    shutil.rmtree(ROOT / "out/demo", onexc=writable)
REPO.mkdir(parents=True)
python = Path(sys.executable).as_posix()
for name, text in {"spec.md": SPEC, "a.xml": FIRST, "b.xml": SECOND, "fake_test.py": FAKE,
                   "crucible.toml": f"[stages.e2e]\ncommand = '\"{python}\" fake_test.py'\n"
                                    "results = \"results\"\nretries = 1\n",
                   "kunden.csv": "name,mail\nTest,test@example.org\n"}.items():
    (REPO / name).write_text(text, encoding="utf-8")
subprocess.run(["git", "-C", str(REPO), "init", "-q"], check=True)
subprocess.run(["git", "-C", str(REPO), "-c", "user.name=Demo", "-c", "user.email=demo@example.org",
                "commit", "-q", "--allow-empty", "-m", "Demo"], check=True)

run(0, "run", "--stage", "e2e", "--repo", REPO, "--spec", REPO / "spec.md",
    "--summary", ROOT / "out/demo/summary.json", "--events", ROOT / "out/demo/events.jsonl")
print("\nDer Lauf ist grün. AK-2 war aber erst im zweiten Versuch grün und zählt deshalb nicht als Beleg.")
run(1, "evidence", REPO / "a.xml", "--spec", REPO / "spec.md")
run(0, "pii-scan", REPO / "kunden.csv")
print("\nDemo in Ordnung")
