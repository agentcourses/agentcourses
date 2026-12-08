import json
import shlex
import shutil
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from agentcourses import SPEC_VERSION
from agentcourses.cli import main
from agentcourses.conformance import mismatch, run_suite, run_traces
from agentcourses.markdown import FrontmatterError, load_yaml

ROOT = Path(__file__).parents[1]


def test_yaml_uses_only_core_scalar_resolution():
    assert load_yaml("date: 2026-12-07\nbinary: 0b101\nunderscores: 1_000\n<<: data\nint: 0o10\nfloat: 1E3\n") == {
        "date": "2026-12-07", "binary": "0b101", "underscores": "1_000", "<<": "data", "int": 8, "float": 1000.0,
    }


@pytest.mark.parametrize("text", ["1: data", "a: &alias data", "a: !!str data", "a: .nan", "a: one\na: two"])
def test_yaml_refuses_values_outside_the_profile(text):
    with pytest.raises(FrontmatterError):
        load_yaml(text)


def test_validate_json_reports_out_of_range_yaml_escape(tmp_path, capsys):
    (tmp_path / "COURSE.md").write_text(
        f'---\nspec: "{SPEC_VERSION}"\ndescription: "\\U00110000"\n---\n',
        encoding="utf-8",
    )
    assert main(["validate", str(tmp_path), "--json"]) == 1
    captured = capsys.readouterr()
    report = json.loads(captured.out)
    assert report["valid"] is False
    assert [error["code"] for error in report["errors"]] == ["bad-frontmatter"]
    assert captured.err == ""


def test_fixture_commands_require_trust(tmp_path, monkeypatch, capsys):
    course = tmp_path / "build-an-agent"
    shutil.copytree(ROOT / "examples" / course.name, course)
    calls = []
    exits = iter([1, 0, 1, 0])

    def run(*args, **kwargs):
        calls.append((args, kwargs))
        return SimpleNamespace(returncode=next(exits))

    monkeypatch.setattr("agentcourses.fixtures.subprocess.run", run)
    assert main(["test", str(course)]) == 0
    assert "no commands run" in capsys.readouterr().out
    assert calls == []
    assert main(["test", str(course), "--trust-course"]) == 0
    assert len(calls) == 4


@pytest.mark.parametrize("trust", [[], ["--trust-course"]])
def test_missing_coverage_fails_before_any_fixture(tmp_path, monkeypatch, capsys, trust):
    course = tmp_path / "build-an-agent"
    shutil.copytree(ROOT / "examples" / course.name, course)
    shutil.rmtree(course / "basics/add-a-tool/checks/fixtures")
    monkeypatch.setattr("agentcourses.fixtures.subprocess.run", lambda *a, **kw: pytest.fail("ran a fixture"))
    assert main(["test", str(course), *trust]) == 1
    assert "add-a-tool/tool-registered/fail" in capsys.readouterr().out


@pytest.mark.parametrize(("expected", "actual"), [(True, 1), (1, True), (1, 1.0)])
def test_conformance_preserves_json_types(expected, actual):
    assert mismatch({"value": expected}, {"value": actual}, "") is not None


def adapter(tmp_path, code):
    script = tmp_path / "adapter.py"
    script.write_text(code, encoding="utf-8")
    return f"{shlex.quote(sys.executable)} {shlex.quote(str(script))}"


def test_reader_fails_valid_json_with_nonzero_exit(tmp_path):
    cases = tmp_path / "cases"
    case = cases / "sample"
    case.mkdir(parents=True)
    (case / "expected.json").write_text('{"course":"sample","valid":true}', encoding="utf-8")
    outcomes = run_suite(adapter(tmp_path, "print('{\"valid\":true}'); raise SystemExit(1)"), cases)
    assert [(item.ok, item.detail) for item in outcomes] == [(False, "adapter exited 1; expected exit 0")]


def test_trace_harness_compares_events_not_just_success(tmp_path):
    cases = tmp_path / "traces"
    shutil.copytree(ROOT / "conformance/traces/05-explain-lock", cases / "explain-lock")
    code = """
import json, sys
with open(sys.argv[1]) as fp:
    scenario = json.load(fp)
events = {"learner-start-explain": "explain-started", "agent-mutate": "edit-blocked", "judge-explain": "explain-judged"}
print(json.dumps({"events": [{"event": events[step["action"]]} for step in scenario["steps"]]}))
"""
    assert all(result.ok for result in run_traces(adapter(tmp_path, code), cases))
    results = run_traces(adapter(tmp_path, code.replace("edit-blocked", "edited")), cases)
    assert [result.ok for result in results] == [False]
    assert ".events[1].event" in results[0].detail


def test_capabilities_does_not_claim_execution(capsys):
    assert main(["capabilities"]) == 0
    assert json.loads(capsys.readouterr().out) == {"formats": {"0.1": ["reader"], SPEC_VERSION: ["reader"]}}
