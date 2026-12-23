"""Zusammenfassung als Text und als Ereignis nach dem Vertrag test.completed."""

from datetime import date, timedelta

from crucible import events


def table(criteria: list[dict]) -> str:
    lines = []
    for item in criteria:
        mark = "!" if item["critical"] and item["status"] != "belegt" else " "
        lines.append(f"{mark} {item['id']:7}{item['status']:18}{len(item['evidence'])} Tests"
                     f"{'  kritisch' if item['critical'] else ''}")
    return "\n".join(lines)


def text(summary: dict) -> str:
    counts = summary["counts"]
    lines = [f"Stufe {summary['stage']}: {'grün' if summary['status'] == 'passed' else 'ROT'} "
             f"({counts['passed']} grün, {counts['failed']} rot, {counts['skipped']} übersprungen, "
             f"{counts['flaky']} flaky, {counts['quarantined']} in Quarantäne)"]
    lines += [f"  {problem}" for problem in summary["problems"]]
    lines += [f"  rot: {item['test']}: {item['message']}" for item in summary["failed"]]
    lines += [f"  flaky: {test}" for test in summary["flaky"]]
    return "\n".join(filter(None, [*lines, table(summary["criteria"])]))


def build(summary: dict, repo: str, commit: str, digest: str | None, today: date) -> list[dict]:
    counts = summary["counts"]
    payload = {
        "repo": repo, "commit": commit, "stage": summary["stage"], "test_run_id": summary["test_run_id"],
        # Der Vertrag kennt keinen Zähler für flaky. Bestanden ist ein solcher Test, belegen darf er nichts.
        "counts": {"passed": counts["passed"] + counts["flaky"], "failed": counts["failed"],
                   "skipped": counts["skipped"], "quarantined": counts["quarantined"]},
        "duration_seconds": summary["duration_s"],
        "criteria_evidence": [{"criterion_id": c["id"], "test": e["test"], "status": e["status"]}
                              for c in summary["criteria"] for e in c["evidence"]],
    }
    if digest:
        payload["artifact_digest"] = digest
    flaky = [events.build("test.flaky_detected", {
        "repo": repo, "test": test, "commit": commit, "suggested_until": str(today + timedelta(days=14)),
    }, key=f"{repo}|{commit}|{test}") for test in summary["flaky"]]
    return [events.build("test.completed", payload, key=summary["test_run_id"]), *flaky]
