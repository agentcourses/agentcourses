"""Check package tags, published install references and immutable format entries."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import tomllib
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = "spec/releases.json"
REPO = "https://github.com/agentcourses/agentcourses"
TAGGED_GIT = re.compile(r"git\+" + re.escape(REPO) + r"(?:\.git)?@([^\s`\"'<>]+)")
INDEX_INSTALL = re.compile(r"(?:uvx|uv (?:tool (?:run|install)|pip install)|(?:python -m )?pip install)[^\n`]*")
PACKAGE = re.compile(r"(?<![-/\w])agentcourses(?:==([a-zA-Z0-9.]+))?(?![-\w])")


def package_tag(version: str) -> str:
    match = re.fullmatch(r"([0-9]+\.[0-9]+\.[0-9]+)(?:(a|b|rc)([0-9]+))?", version)
    if not match:
        raise ValueError(f"unsupported package release version: {version}")
    base, kind, number = match.groups()
    label = {"a": "alpha", "b": "beta", "rc": "rc"}
    return f"v{base}-{label[kind]}.{number}" if kind else f"v{base}"


def git(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


def verify_immutability(manifest: dict, base: str) -> None:
    commit = git("rev-parse", "--verify", f"{base}^{{commit}}")
    if commit.returncode:
        raise ValueError(f"cannot resolve release manifest base: {base}")
    base_manifest = git("show", f"{commit.stdout.strip()}:{MANIFEST}")
    if base_manifest.returncode:
        return
    for version, entry in json.loads(base_manifest.stdout)["releases"].items():
        current = manifest["releases"].get(version)
        if not current or current.get("tag") != entry.get("tag"):
            raise ValueError(f"format snapshot disappeared or changed tag: {version}")
        if (entry.get("commit") or tag_exists(entry["tag"])) and current != entry:
            raise ValueError(f"immutable release entry changed or disappeared: {version}")


def tag_exists(tag: str) -> bool:
    return git("show-ref", "--verify", "--quiet", f"refs/tags/{tag}").returncode == 0


def verify_tagged_snapshots(manifest: dict) -> None:
    for version, entry in manifest["releases"].items():
        tag = entry.get("tag")
        if not tag or not tag_exists(tag):
            continue
        data = git("show", f"refs/tags/{tag}:{MANIFEST}")
        if data.returncode or json.loads(data.stdout)["releases"].get(version) != entry:
            raise ValueError(f"format snapshot does not match its release tag: {version} ({tag})")


def install_references(text: str) -> tuple[set[str], set[tuple[str, str]]]:
    tags = set(TAGGED_GIT.findall(text))
    packages = set()
    for command in INDEX_INSTALL.findall(text):
        if "git+" in command or " --from ." in command or " -e " in command:
            continue
        registry = "test.pypi.org" if "test.pypi.org" in command else "pypi.org"
        for version in PACKAGE.findall(command):
            packages.add((registry, version))
    return tags, packages


def verify_docs() -> None:
    for path in [ROOT / "README.md", *sorted((ROOT / "site/src/content/docs").rglob("*.md*"))]:
        tags, packages = install_references(path.read_text(encoding="utf-8"))
        for tag in sorted(tags):
            if not tag_exists(tag):
                raise ValueError(f"{path.relative_to(ROOT)} references a missing Git tag: {tag}")
        for registry, version in sorted(packages):
            endpoint = f"https://{registry}/pypi/agentcourses/{version + '/' if version else ''}json"
            try:
                with urlopen(endpoint, timeout=15) as response:
                    if not json.load(response)["urls"]:
                        raise ValueError("no published files")
            except (OSError, ValueError, KeyError) as error:
                raise ValueError(f"{path.relative_to(ROOT)} cannot install from {endpoint}: {error}") from error


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", help="compare immutable format entries with this Git commit")
    parser.add_argument("--tag", help="check that the release tag matches the Python package version")
    args = parser.parse_args()

    try:
        manifest = json.loads((ROOT / MANIFEST).read_text(encoding="utf-8"))
        verify_tagged_snapshots(manifest)
        if args.base:
            verify_immutability(manifest, args.base)
        if args.tag:
            project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
            expected = package_tag(project["project"]["version"])
            if args.tag != expected:
                raise ValueError(f"{args.tag} does not match package version; expected {expected}")
            if manifest["releases"][manifest["current"]].get("tag") != expected:
                raise ValueError(f"{expected} does not match the current format manifest")
        verify_docs()
    except ValueError as error:
        parser.exit(1, f"{error}\n")
    print("Release tags, install references and format manifest checked.")


if __name__ == "__main__":
    main()
