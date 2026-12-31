#!/usr/bin/env python3
"""Verify the committed DIO Intro route is reproducible from its pinned source."""
from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCK_PATH = ROOT / "metadata/dio-intro-deployment.json"


def run(command: list[str], cwd: Path | None = None) -> str:
    result = subprocess.run(
        command,
        cwd=cwd,
        check=True,
        text=True,
        capture_output=True,
    )
    if result.stdout:
        print(result.stdout.strip())
    return result.stdout.strip()


def fail(message: str) -> None:
    raise SystemExit("DIO Intro deployment integrity failed: " + message)


def main() -> int:
    lock = json.loads(LOCK_PATH.read_text(encoding="utf-8"))
    repository = lock["source_repository"]
    commit = lock["source_commit"]
    target = ROOT / lock["target_path"]

    if repository != "dan-beranek-apps/dio-intro":
        fail("unexpected source repository")
    if len(commit) != 40 or any(char not in "0123456789abcdef" for char in commit):
        fail("source commit must be an immutable 40-character SHA")
    if lock["canonical_url"] != "https://apps.danielberanek.cz/dio-intro/":
        fail("unexpected canonical URL")
    if lock["target_path"] != "dio-intro":
        fail("the deploy target must remain the direct /dio-intro/ path")
    if (ROOT / "CNAME").read_text(encoding="utf-8").strip() != "apps.danielberanek.cz":
        fail("the Apps-domain CNAME must remain unchanged")

    host_lock = json.loads((ROOT / "metadata/entity-registry.lock.json").read_text(encoding="utf-8"))
    host_snapshot = (ROOT / "metadata/entity-registry.snapshot.json").read_bytes()
    if host_lock["registry_version"] != lock["registry_version"]:
        fail("host and DIO Intro Entity Registry versions differ")
    if host_lock["registry_commit"] != lock["registry_commit"]:
        fail("host and DIO Intro Entity Registry commits differ")
    if "software-dio-intro" not in host_lock.get("consumed_entities", []):
        fail("DIO Intro is missing from the host's consumed identity set")

    temp_root = Path(tempfile.mkdtemp(prefix="dio-intro-source-"))
    try:
        source_dir = temp_root / "source"
        source_dir.mkdir()
        run(["git", "init"], cwd=source_dir)
        run(["git", "remote", "add", "origin", f"https://github.com/{repository}.git"], cwd=source_dir)
        run(["git", "fetch", "--depth=1", "origin", commit], cwd=source_dir)
        run(["git", "checkout", "--detach", "FETCH_HEAD"], cwd=source_dir)
        actual_commit = run(["git", "rev-parse", "HEAD"], cwd=source_dir)
        if actual_commit != commit:
            fail(f"source checkout mismatch: expected {commit}, got {actual_commit}")

        app_lock = json.loads((source_dir / "metadata/entity-registry.lock.json").read_text(encoding="utf-8"))
        app_snapshot = (source_dir / "metadata/entity-registry.snapshot.json").read_bytes()
        if app_lock["registry_version"] != lock["registry_version"]:
            fail("source app uses a different Entity Registry version")
        if app_lock["registry_commit"] != lock["registry_commit"]:
            fail("source app uses a different Entity Registry commit")
        if app_snapshot != host_snapshot:
            fail("host and source app do not carry the same registry snapshot")

        run(["node", "scripts/validate-entity-registry.mjs"], cwd=source_dir)
        run(["node", "scripts/build-site.mjs"], cwd=source_dir)
        run(["node", "scripts/smoke-test.mjs"], cwd=source_dir)

        built = source_dir / "dist"
        if not built.is_dir() or not target.is_dir():
            fail("build output or published target directory is missing")
        expected_files = {
            path.relative_to(built).as_posix()
            for path in built.rglob("*")
            if path.is_file()
        }
        published_files = {
            path.relative_to(target).as_posix()
            for path in target.rglob("*")
            if path.is_file()
        }
        if expected_files != published_files:
            missing = sorted(expected_files - published_files)
            extra = sorted(published_files - expected_files)
            fail(f"published file set differs; missing={missing}, extra={extra}")
        for relative in sorted(expected_files):
            if (built / relative).read_bytes() != (target / relative).read_bytes():
                fail(f"published file differs from pinned build: {relative}")

        html = (target / "index.html").read_text(encoding="utf-8")
        if "https://apps.danielberanek.cz/dio-intro/#software" not in html:
            fail("published page is missing its canonical application @id")
        if "#K6" in html or "K6 Semantic Connectome" in html:
            fail("historical internal identifier must not appear in DIO Intro")
        if (target / "robots.txt").exists() or (target / "sitemap.xml").exists():
            fail("robots.txt and sitemap.xml must remain at the Apps-domain origin root")

        print(f"PASS DIO Intro source pin: {commit}")
        print(f"PASS direct route: {lock['canonical_url']}")
        print(f"PASS source/build/published output: {len(expected_files)} identical files")
        print("PASS CNAME and Entity Registry coherence")
    finally:
        shutil.rmtree(temp_root, ignore_errors=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
