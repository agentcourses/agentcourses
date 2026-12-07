"""Install each built distribution into a fresh environment outside the checkout."""

import json
import os
import shlex
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def smoke(distribution: Path, package_version: str) -> None:
    with tempfile.TemporaryDirectory(prefix="agentcourses-release-") as directory:
        root = Path(directory)
        venv = root / "environment"
        python = venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        subprocess.run(["uv", "venv", "--python", sys.executable, str(venv)], cwd=root, check=True)
        subprocess.run(["uv", "pip", "install", "--python", str(python), str(distribution)], cwd=root, check=True)
        cli = [str(python), "-m", "agentcourses"]

        def run(*args):
            return subprocess.check_output([*cli, *args], cwd=root, text=True, encoding="utf-8")

        assert run("--version").strip() == f"agentcourses {package_version}"
        assert json.loads(run("capabilities"))["formats"]["0.1"] == ["reader"]
        course = str(ROOT / "examples/minimal")
        assert json.loads(run("validate", course, "--json"))["valid"]
        assert "no commands run" in run("test", course)
        adapter = shlex.join(cli + ["describe"])
        summary = run("conformance", "--adapter", adapter).splitlines()[-1]
        assert not summary.startswith("0 cases")
        print(f"{distribution.name}: {summary}", flush=True)
        subprocess.run(
            [str(python), "-c", "from importlib.resources import files; "
             "assert files('agentcourses').joinpath('conformance_traces/05-explain-lock/input.json').is_file()"],
            cwd=root, check=True,
        )


def main() -> None:
    manifest = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    directory = Path(sys.argv[1]).resolve()
    for pattern in ("*.whl", "*.tar.gz"):
        distribution, = directory.glob(pattern)
        smoke(distribution, manifest["project"]["version"])


if __name__ == "__main__":
    main()
