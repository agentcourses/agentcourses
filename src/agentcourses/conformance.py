"""Compare a runner's reading of each conformance case with the expected reading."""

from __future__ import annotations

import json
import shlex
import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Outcome:
    case: str
    ok: bool
    detail: str = ""


def cases_dir() -> Path:
    packaged = Path(__file__).parent / "conformance_cases"
    return packaged if packaged.is_dir() else Path(__file__).parents[2] / "conformance" / "cases"


def run_suite(adapter: str, cases: Path | None = None) -> list[Outcome]:
    """Run `<adapter> <course-folder>` for every case and compare its JSON output."""
    return _run_cases(adapter, cases or cases_dir(), trace=False)


def run_traces(adapter: str, cases: Path | None = None) -> list[Outcome]:
    """Run a host simulator adapter against deterministic behaviour vectors."""
    packaged = Path(__file__).parent / "conformance_traces"
    source = Path(__file__).parents[2] / "conformance" / "traces"
    return _run_cases(adapter, cases or (packaged if packaged.is_dir() else source), trace=True)


def _run_cases(adapter, cases, *, trace):
    outcomes = []
    for case in sorted(p for p in cases.iterdir() if p.is_dir()):
        expected = json.loads((case / "expected.json").read_text(encoding="utf-8"))
        input_path = case / ("input.json" if trace else expected.pop("course"))
        try:
            done = subprocess.run(
                [*shlex.split(adapter), str(input_path)], capture_output=True, text=True,
                encoding="utf-8", timeout=60
            )
            if done.returncode != 0:
                outcomes.append(Outcome(case.name, False, f"adapter exited {done.returncode}; expected exit 0"))
                continue
            actual = json.loads(done.stdout)
        except (subprocess.TimeoutExpired, OSError, ValueError) as error:
            outcomes.append(Outcome(case.name, False, f"no JSON reading: {error}"))
            continue
        problem = mismatch(expected, actual, "")
        outcomes.append(Outcome(case.name, problem is None, problem or ""))
    return outcomes


def mismatch(expected, actual, where: str) -> str | None:
    """Match listed fields; lists and preference maps must match in full."""
    if type(expected) is not type(actual):
        return f"{where}: expected {json.dumps(expected)}, got {json.dumps(actual)}"
    if isinstance(expected, dict):
        if where.endswith(".preferences") and expected.keys() != actual.keys():
            return f"{where}: expected {json.dumps(expected)}, got {json.dumps(actual)}"
        for key, value in expected.items():
            if key not in actual:
                return f"{where}.{key}: missing"
            problem = mismatch(value, actual[key], f"{where}.{key}")
            if problem:
                return problem
        return None
    if isinstance(expected, list):
        if len(actual) != len(expected):
            return f"{where}: expected {json.dumps(expected)}, got {json.dumps(actual)}"
        for index, (want, got) in enumerate(zip(expected, actual)):
            problem = mismatch(want, got, f"{where}[{index}]")
            if problem:
                return problem
        return None
    if expected != actual:
        return f"{where}: expected {json.dumps(expected)}, got {json.dumps(actual)}"
    return None
