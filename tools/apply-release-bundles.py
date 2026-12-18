#!/usr/bin/env python3
"""Restore the release's local Git commits onto the pinned Android checkout."""

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys


def git(directory, *arguments):
    result = subprocess.run(
        ["git", "-C", str(directory), *arguments], capture_output=True, text=True
    )
    if result.returncode:
        detail = result.stderr.strip() or result.stdout.strip()
        raise ValueError(f"{directory}: git {arguments[0]} failed: {detail}")
    return result.stdout.strip()


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def apply_bundles(checkout, kit, check_only):
    projects = json.loads((kit / "projects.json").read_text())["projects"]
    pending = []
    for entry in projects:
        project = (checkout / entry["path"]).resolve()
        bundle = (kit / entry["bundle"]).resolve()
        target = entry["revision"]
        if Path(git(project, "rev-parse", "--show-toplevel")).resolve() != project:
            raise ValueError(f"{entry['path']}: expected a separate Repo project")
        if git(project, "status", "--porcelain"):
            raise ValueError(f"{entry['path']}: working tree has local changes")
        current = git(project, "rev-parse", "HEAD")
        if current not in (entry["base"], target):
            raise ValueError(
                f"{entry['path']}: found {current}, expected base {entry['base']}"
                f" or release revision {target}"
            )
        if sha256(bundle) != entry["sha256"]:
            raise ValueError(f"{bundle.name}: SHA-256 mismatch")
        if git(project, "bundle", "list-heads", str(bundle)) != f"{target} HEAD":
            raise ValueError(f"{bundle.name}: unexpected Git bundle revision")
        git(project, "bundle", "verify", "--quiet", str(bundle))
        if current == entry["base"]:
            pending.append((project, bundle, target))

    print(f"Checked {len(projects)} projects. {len(pending)} need the release commits.")
    if check_only:
        return

    for project, bundle, target in pending:
        git(project, "fetch", "--no-tags", str(bundle), "HEAD")
        if git(project, "rev-parse", "FETCH_HEAD") != target:
            raise ValueError(f"{project}: fetched an unexpected revision")

    for project, _, target in pending:
        git(project, "checkout", "--quiet", "--detach", "--no-overwrite-ignore", target)
        print(f"{project.relative_to(checkout)} {target}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path, help="root of the synced Android source")
    parser.add_argument(
        "--kit", type=Path, default=Path(__file__).resolve().parent,
        help="directory containing projects.json and the Git bundles"
    )
    parser.add_argument("--check", action="store_true", help="check without applying")
    args = parser.parse_args()
    try:
        apply_bundles(args.checkout.resolve(), args.kit.resolve(), args.check)
    except (OSError, KeyError, ValueError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
