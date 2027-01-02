import threading
from datetime import date
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from crucible import criteria, pii, quarantine, reporting, results, runner, smoke
from crucible.cli import main
from crucible.results import Test

TODAY = date(2026, 12, 22)
SPEC = """### AK-1
- **Kritisch** ja
### AK-2: Rückfrage
- ohne Merkmal
### AK-3
- **Kritisch:** ja
"""


def junit(*cases):
    body = "".join(f'<testcase classname="S" name="{name}" time="1,000.5">{inner}</testcase>' for name, inner in cases)
    return f"<testsuites><testsuite>{body}</testsuite></testsuites>"


FAIL = '<failure message="kaputt"/>'


def execute(root, *attempts):
    """Schreibt je Aufruf das nächste Ergebnis, wie ein echter Testlauf."""
    queue = list(attempts)

    def call(command, cwd):
        code, text = queue.pop(0)
        if text is not None:
            (root / "r").mkdir(exist_ok=True)
            (root / "r/x.xml").write_text(text, encoding="utf-8")
        return code

    return call


def stage(retries=0):
    return runner.Stage("unit", "egal", "r", retries)


def status(evidence):
    return {item.criterion.id: item.status for item in evidence}


def test_reads_every_outcome():
    root = [("a", ""), ("b", FAIL), ("c", "<skipped/>"), ("d", "<flakyFailure/>"), ("e", "<error>x\ny</error>")]
    import tempfile
    from pathlib import Path
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "x.xml"
        path.write_text(junit(*root), encoding="utf-8")
        tests = results.read(results.files([Path(folder)]))
    assert [t.status for t in tests] == ["passed", "failed", "skipped", "flaky", "failed"]
    assert tests[0].duration == 1000.5
    assert tests[4].message == "x"


@pytest.mark.parametrize("name, expected", [
    ("storniert [AK-3]", {"AK-3"}), ("test_ak12_storno", {"AK-12"}), ("AK-1 und AK-2", {"AK-1", "AK-2"}),
    ("test_break3", set()), ("SAK-3", set()),
])
def test_criterion_in_test_names(name, expected):
    assert criteria.mentioned(name) == expected


def test_spec_criteria_with_critical_mark():
    found = criteria.from_spec(SPEC)
    assert [(c.id, c.critical) for c in found] == [("AK-1", True), ("AK-2", False), ("AK-3", True)]


def test_only_green_tests_prove_a_criterion():
    tests = [Test("[AK-1] a", "passed"), Test("[AK-1] b", "failed"), Test("[AK-2]", "flaky")]
    assert status(criteria.evaluate(tests, criteria.from_spec(SPEC))) == {
        "AK-1": "fehlgeschlagen", "AK-2": "nur_flaky", "AK-3": "ohne_test"}


def test_ak2_a_quarantined_test_proves_nothing(tmp_path):
    (tmp_path / quarantine.FILE).write_text(
        "- {test: 'S › [AK-1] x', reason: Zeit, owner: qa, until: 2026-12-30}\n", encoding="utf-8")
    summary = runner.run(stage(), tmp_path, criteria.from_spec(SPEC), TODAY,
                         execute(tmp_path, (1, junit(("[AK-1] x", FAIL)))))
    assert summary["status"] == "passed"
    assert summary["criteria"][0]["status"] == "nur_flaky"
    event = reporting.build(summary, "shop", "a" * 40, None, TODAY)[0]
    assert event["payload"]["criteria_evidence"] == [
        {"criterion_id": "AK-1", "test": "S › [AK-1] x", "status": "skipped"}]


@pytest.mark.parametrize("until, message", [("2026-12-21", "abgelaufen"), ("2027-03-01", "länger als 30")])
def test_ak6_expired_or_endless_quarantine_is_red(tmp_path, until, message):
    (tmp_path / quarantine.FILE).write_text(
        f"- {{test: x, reason: y, owner: qa, until: {until}}}\n", encoding="utf-8")
    summary = runner.run(stage(), tmp_path, [], TODAY, execute(tmp_path, (0, junit(("a", "")))))
    assert summary["status"] == "failed"
    assert message in summary["problems"][0]


def test_ak7_red_then_green_is_flaky_and_reported(tmp_path):
    summary = runner.run(stage(retries=1), tmp_path, [], TODAY,
                         execute(tmp_path, (1, junit(("[AK-1] a", FAIL))), (0, junit(("[AK-1] a", "")))))
    assert summary["status"] == "passed"
    assert summary["flaky"] == ["S › [AK-1] a"]
    items = reporting.build(summary, "shop", "a" * 40, None, TODAY)
    assert [i["event_type"] for i in items] == ["test.completed", "test.flaky_detected"]
    assert summary["criteria"][0]["status"] == "nur_flaky"


@pytest.mark.parametrize("attempt, message", [
    ((0, None), "Keine Testergebnisse"), ((1, junit(("a", ""))), "Exit-Code 1")])
def test_empty_or_crashed_runs_are_never_green(tmp_path, attempt, message):
    summary = runner.run(stage(), tmp_path, [], TODAY, execute(tmp_path, attempt))
    assert summary["status"] == "failed"
    assert message in summary["problems"][0]


def test_results_of_an_older_run_do_not_count(tmp_path):
    import os
    (tmp_path / "r").mkdir()
    (tmp_path / "r/alt.xml").write_text(junit(("a", "")), encoding="utf-8")
    os.utime(tmp_path / "r/alt.xml", (1, 1))
    summary = runner.run(stage(), tmp_path, [], TODAY, execute(tmp_path, (0, None)))
    assert summary["status"] == "failed"


def test_ak3_personal_data_with_file_and_line(tmp_path, capsys):
    path = tmp_path / "fixture.json"
    path.write_text('{\n"mail": "max.mustermann@firma.de"}', encoding="utf-8")
    assert main(["pii-scan", str(tmp_path)]) == 1
    assert f"{path}:2: E-Mail" in capsys.readouterr().out
    assert main(["pii-scan", str(tmp_path), "--allow-domain", "firma.de"]) == 0


def test_pii_scan_reads_named_files_in_skipped_folders(tmp_path, capsys):
    path = tmp_path / "out" / "export.log"
    path.parent.mkdir()
    path.write_text("max@firma.de\n", encoding="utf-8")
    assert main(["pii-scan", str(path)]) == 1
    assert f"{path}:1: E-Mail" in capsys.readouterr().out


def test_pii_scan_never_passes_without_reading_a_file(tmp_path, capsys):
    assert main(["pii-scan", str(tmp_path)]) == 2
    assert "keine Datei geprüft" in capsys.readouterr().err
    assert main(["pii-scan", str(tmp_path / "fehlt.csv")]) == 2


@pytest.mark.parametrize("text, kinds", [
    ("a@example.org b@sub.example.com c@beispiel.test", []),
    ("DE02 1203 0000 0000 2020 51", ["IBAN"]),
    ("DE02 1203 0000 0000 2020 52", []),
    ("DE89370400440532013000", []),
    ("+49 170 1234567", ["Telefon"]),
    ("2026-12-22T10:00:00+01:00 und 1.2.3", []),
])
def test_pii_rules(text, kinds):
    assert [kind for _, kind in pii.scan_text(text)] == kinds


def test_evidence_command_blocks_on_critical_gaps(tmp_path):
    (tmp_path / "spec.md").write_text(SPEC, encoding="utf-8")
    (tmp_path / "x.xml").write_text(junit(("[AK-1]", ""), ("[AK-3]", "")), encoding="utf-8")
    call = ["evidence", str(tmp_path / "x.xml"), "--spec", str(tmp_path / "spec.md")]
    assert main(call) == 0
    (tmp_path / "x.xml").write_text(junit(("[AK-1]", "")), encoding="utf-8")
    assert main(call) == 1


FACTORY = "---\nformat: factory-spec/v1\nref: 'SPEC-7'\ntitle: x\n---\n" + SPEC


@pytest.mark.parametrize("name, expected", [
    ("SPEC-7#AK-1 RO-1", {"AK-1"}), ("[SPEC-7#AK-1, SPEC-9#AK-2]", {"AK-1"}), ("[AK-3]", {"AK-3"}),
    ("SPEC-9#AK-1", set()), ("SPEC-77#AK-1", set()), ("spec-7#AK-1", set())])
def test_a_reference_to_another_spec_proves_nothing(name, expected):
    assert criteria.mentioned(name, "SPEC-7") == expected


def test_spec_ref_comes_only_from_the_frontmatter():
    assert criteria.spec_ref(FACTORY) == "SPEC-7"
    assert criteria.spec_ref("---\nref: SPEC-8\n---\n") == "SPEC-8"
    assert criteria.spec_ref(SPEC + "ref: SPEC-9\n") is None
    assert criteria.spec_ref("---\ntitle: x\n---\nref: SPEC-9\n") is None


def test_evidence_command_ignores_tests_of_another_spec(tmp_path):
    (tmp_path / "spec.md").write_text(FACTORY, encoding="utf-8")
    call = ["evidence", str(tmp_path / "x.xml"), "--spec", str(tmp_path / "spec.md")]
    (tmp_path / "x.xml").write_text(junit(("SPEC-7#AK-1", ""), ("SPEC-9#AK-3", "")), encoding="utf-8")
    assert main(call) == 1
    (tmp_path / "x.xml").write_text(junit(("SPEC-7#AK-1", ""), ("SPEC-7#AK-3", "")), encoding="utf-8")
    assert main(call) == 0
    assert main([*call, "--require", "all"]) == 1


def test_evidence_without_any_result_is_an_error(tmp_path, capsys):
    (tmp_path / "spec.md").write_text("### AK-1\n", encoding="utf-8")
    (tmp_path / "leer").mkdir()
    assert main(["evidence", str(tmp_path / "leer"), "--spec", str(tmp_path / "spec.md")]) == 2
    assert "keine Testergebnisse" in capsys.readouterr().err


@pytest.mark.parametrize("required, expected", [(None, "passed"), ("critical", "failed"), ("all", "failed")])
def test_required_criteria_turn_a_green_stage_red(tmp_path, required, expected):
    summary = runner.run(stage(), tmp_path, criteria.from_spec(SPEC), TODAY,
                         execute(tmp_path, (0, junit(("[AK-1]", "")))), required=required)
    assert summary["status"] == expected
    assert summary["problems"] == {None: [], "critical": ["ohne Beleg: AK-3"],
                                   "all": ["ohne Beleg: AK-2, AK-3"]}[required]


def test_run_names_critical_gaps_even_when_green(tmp_path, capsys):
    (tmp_path / "spec.md").write_text(SPEC, encoding="utf-8")
    (tmp_path / "a.xml").write_text(junit(("[AK-1]", "")), encoding="utf-8")
    (tmp_path / "t.py").write_text("import shutil, os\nos.makedirs('r', exist_ok=True)\n"
                                   "shutil.copyfile('a.xml', 'r/x.xml')\n", encoding="utf-8")
    import sys
    (tmp_path / "crucible.toml").write_text(
        f"[stages.unit]\ncommand = '\"{sys.executable}\" t.py'\nresults = \"r\"\n", encoding="utf-8")
    call = ["run", "--stage", "unit", "--repo", str(tmp_path)]
    assert main([*call, "--spec", str(tmp_path / "spec.md")]) == 0
    assert "ohne Beleg: AK-3" in capsys.readouterr().out
    assert main([*call, "--spec", str(tmp_path / "spec.md"), "--require", "critical"]) == 1
    assert main([*call, "--require", "critical"]) == 2


def test_config_typos_are_errors(tmp_path):
    path = tmp_path / "crucible.toml"
    path.write_text('[stages.unti]\ncommand="x"\nresults="r"\n', encoding="utf-8")
    with pytest.raises(ValueError, match="unti"):
        runner.load(path)


def test_smoke_checks_status_and_reachability():
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200 if self.path == "/ok" else 503)
            self.end_headers()

        def log_message(self, *_):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}"
    assert smoke.request(f"{base}/ok", 200, 5000)[0]
    assert smoke.request(f"{base}/x", 200, 5000) == (False, "HTTP 503, erwartet 200")
    server.shutdown()
    server.server_close()
    assert not smoke.request(f"{base}/ok", 200, 5000, timeout=2)[0]
    with pytest.raises(ValueError):
        smoke.request("file:///etc/passwd", 200, 1)
