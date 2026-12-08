"""A clean site build keeps published schema addresses immutable."""

import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).parents[1]
PUBLISHED_0_1 = "616002d0869870fc9fc6a1cca17887f28d55f645"


def test_release_inputs_keep_lf_on_all_checkouts():
    paths = (
        "spec/specification.md", "schemas/course.schema.json", "schemas/0.1/course.schema.json",
        "conformance/cases/01-minimal-course/expected.json", "conformance/traces/05-explain-lock/input.json",
    )
    attributes = subprocess.check_output(
        ["git", "check-attr", "eol", "--", *paths], cwd=ROOT, text=True
    )
    assert attributes.splitlines() == [f"{path}: eol: lf" for path in paths]


def test_clean_site_serves_both_spec_schema_and_vector_sets():
    output = ROOT / "site/public/schemas"
    shutil.rmtree(output, ignore_errors=True)
    output.mkdir(parents=True)
    stale = output / "stale.json"
    stale.write_text("{}", encoding="utf-8")
    subprocess.run(["node", "site/scripts/copy-releases.mjs"], cwd=ROOT, check=True)
    assert not stale.exists()
    names = {p.name for p in (ROOT / "schemas").glob("*.json")}
    assert {p.name for p in output.iterdir()} == {"0.1", "1.0.0-rc.1"}
    for version in ("0.1", "1.0.0-rc.1"):
        public = output.parent
        archive = public / "specification" / version / "specification.md"
        source = subprocess.check_output(
            ["git", "show", f"{PUBLISHED_0_1}:spec/specification.md"], cwd=ROOT
        ) if version == "0.1" else (ROOT / "spec/specification.md").read_bytes()
        assert archive.read_bytes() == source
        index = json.loads((public / "conformance" / version / "index.json").read_text())
        assert index["version"] == version
        assert f"/conformance/{version}/cases/01-minimal-course/expected.json" in index["files"]
        assert all((public / path.lstrip("/")).is_file() for path in index["files"])
        assert {p.name for p in (output / version).iterdir()} == names
        for name in names:
            schema = output / version / name
            assert json.loads(schema.read_text())["$id"] == (
                f"https://agentcourses.io/schemas/{version}/{name}"
            )
            expected = (
                subprocess.check_output(
                    ["git", "show", f"{PUBLISHED_0_1}:schemas/{name}"], cwd=ROOT
                )
                if version == "0.1"
                else (ROOT / "schemas" / name).read_bytes()
            )
            assert schema.read_bytes() == expected
            if version == "0.1":
                assert (ROOT / "schemas" / version / name).read_bytes() == expected
