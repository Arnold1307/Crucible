"""Belege aus Tests. Exit-Codes: 0 in Ordnung, 1 Befund, 2 Fehler."""

import argparse
import json
import subprocess
import sys
from datetime import date
from pathlib import Path

from crucible import criteria, events, pii, quarantine, reporting, results, runner, smoke


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="crucible", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    run = commands.add_parser("run", help="Teststufe aus crucible.toml ausführen")
    run.add_argument("--stage", required=True, choices=runner.STAGES)
    run.add_argument("--repo", default=".", type=Path)
    run.add_argument("--spec", type=Path, help="Markdown mit den Akzeptanzkriterien")
    run.add_argument("--require", choices=("critical", "all"),
                     help="rot, wenn diese Kriterien der Spec in dieser Stufe keinen Beleg haben")
    run.add_argument("--summary", type=Path)
    run.add_argument("--events", type=Path)
    run.add_argument("--digest", help="Prüfsumme des getesteten Artefakts")

    evidence = commands.add_parser("evidence", help="vorhandene JUnit-Ergebnisse gegen eine Spec halten")
    evidence.add_argument("results", nargs="+", type=Path)
    evidence.add_argument("--spec", required=True, type=Path)
    evidence.add_argument("--require", choices=("critical", "all"), default="critical",
                          help="welche Kriterien einen Beleg brauchen (Standard: critical)")
    evidence.add_argument("--quarantine", type=Path, default=Path(quarantine.FILE))
    evidence.add_argument("--json", type=Path, dest="output")

    scan = commands.add_parser("pii-scan", help="echte E-Mails, IBANs und Telefonnummern in Testdaten finden")
    scan.add_argument("paths", nargs="+", type=Path)
    scan.add_argument("--allow-domain", action="append", default=[])

    after = commands.add_parser("smoke", help="Dienst nach dem Deploy ansprechen")
    after.add_argument("--target", required=True)
    after.add_argument("--expect", type=int, default=200)
    after.add_argument("--max-ms", type=int, default=2000)
    return parser


def _commit(repo: Path) -> str:
    result = subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], capture_output=True, text=True)
    if result.returncode != 0:
        raise ValueError("--events braucht ein Git-Repo mit mindestens einem Commit")
    return result.stdout.strip()


def _spec(path: Path | None) -> tuple[list[criteria.Criterion], str | None]:
    """Kriterien und Kennung der Spec."""
    if path is None:
        return [], None
    text = path.read_text(encoding="utf-8-sig")
    found = criteria.from_spec(text)
    if not found:
        raise ValueError(f"{path} enthält keine Überschrift mit AK-<Nummer>")
    return found, criteria.spec_ref(text)


def _run(args) -> int:
    stages = runner.load(args.repo / "crucible.toml")
    if args.stage not in stages:
        raise ValueError(f"Stufe {args.stage} fehlt in crucible.toml")
    if args.require and not args.spec:
        raise ValueError("--require braucht --spec")
    spec, ref = _spec(args.spec)
    summary = runner.run(stages[args.stage], args.repo, spec, date.today(), ref=ref, required=args.require)
    print(reporting.text(summary))
    if spec and not args.require and (gaps := criteria.unproven(summary["criteria"], "critical")):
        print(f"Hinweis: kritisch und in dieser Stufe ohne Beleg: {', '.join(gaps)}")
    if args.summary:
        args.summary.parent.mkdir(parents=True, exist_ok=True)
        args.summary.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    if args.events:
        name = args.repo.resolve().name
        events.append(args.events, *reporting.build(summary, name, _commit(args.repo), args.digest, date.today()))
    return 0 if summary["status"] == "passed" else 1


def _evidence(args) -> int:
    entries = quarantine.load(args.quarantine)
    tests = results.read(results.files(args.results))
    if not tests:
        raise ValueError("keine Testergebnisse gefunden; Pfad prüfen")
    spec, ref = _spec(args.spec)
    held = {t.id for t in tests if any(e.matches(t.id) for e in entries)}
    found = [{"id": e.criterion.id, "status": e.status, "critical": e.criterion.critical,
              "evidence": [{"test": t.id, "status": t.status} for t in e.tests]}
             for e in criteria.evaluate(tests, spec, held, ref)]
    print(reporting.table(found))
    proven = sum(item["status"] == criteria.PROVEN for item in found)
    missing = criteria.unproven(found, args.require)
    broken = [item["id"] for item in found if item["id"] in missing or item["status"] == "fehlgeschlagen"]
    print(f"{proven} von {len(found)} Kriterien belegt" + (f", blockierend: {', '.join(broken)}" if broken else ""))
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(found, indent=2, ensure_ascii=False), encoding="utf-8")
    return 1 if broken else 0


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        if args.command == "run":
            return _run(args)
        if args.command == "evidence":
            return _evidence(args)
        if args.command == "pii-scan":
            hits, count = pii.scan(args.paths, set(args.allow_domain))
            for hit in hits:
                print(f"{hit.path}:{hit.line}: {hit.kind}")
            print(f"{len(hits)} Treffer in {count} Dateien")
            if not count:
                raise ValueError("keine Datei geprüft; Pfad und Dateiendungen prüfen")
            return 1 if hits else 0
        passed, message = smoke.request(args.target, args.expect, args.max_ms)
        print(message)
        return 0 if passed else 1
    except (OSError, ValueError) as error:
        print(f"Fehler: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
