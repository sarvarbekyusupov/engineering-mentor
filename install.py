#!/usr/bin/env python3
"""Install the same Engineering Mentor files for local CLI and IDE clients."""
import argparse
import os
from pathlib import Path
import shutil
import sys
import tempfile

NAME = "engineering-mentor"
SOURCE = Path(__file__).resolve().parent / ".agents" / "skills" / NAME
FILES = ("SKILL.md", "agents/openai.yaml", "references/tasks.md",
         "references/teaching.md", "references/journal.md", "scripts/journal.py")
GLOBAL = {"codex": ".agents/skills", "claude": ".claude/skills", "antigravity": ".gemini/config/skills"}
PROJECT = dict(GLOBAL, antigravity=".agents/skills")


def destinations(root, project=False, target="all"):
    paths = PROJECT if project else GLOBAL
    items = {}
    for client, path in paths.items():
        if target in ("all", client):
            items.setdefault(root / path / NAME, []).append(client)
    return items


def status(folder):
    if not os.path.lexists(folder):
        return "missing"
    try:
        if folder.resolve(strict=True) == SOURCE:
            return "source"
        if folder.is_symlink() or not folder.is_dir():
            return "conflict"
        if any(not (folder / f).is_file() or (folder / f).is_symlink()
               or (folder / f).read_bytes() != (SOURCE / f).read_bytes() for f in FILES):
            return "conflict"
        return "verified"
    except (OSError, RuntimeError):
        return "conflict"


def install(folder):
    folder.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".mentor-stage-", dir=folder.parent) as tmp:
        stage = Path(tmp) / NAME
        for name in FILES:
            dest = stage / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(SOURCE / name, dest)
        if status(stage) != "verified":
            raise OSError("Verification failed")
        if os.path.lexists(folder):
            raise FileExistsError(str(folder))
        stage.rename(folder)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", choices=["all", *GLOBAL], default="all")
    parser.add_argument("--project", type=Path, help="Install only in this existing project directory")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="Check each file without changes")
    mode.add_argument("--dry-run", action="store_true", help="List planned destinations without writing")
    args = parser.parse_args()
    if any(not (SOURCE / name).is_file() for name in FILES):
        parser.error("Missing source files. Keep the EngineeringMentor folder together.")
    root = args.project.expanduser().resolve() if args.project else Path.home()
    if not root.is_dir():
        parser.error("Select an existing directory.")
    items = destinations(root, bool(args.project), args.target)
    results = {path: status(path) for path in items}
    conflicts = "conflict" in results.values()
    failed = False
    for path, clients in items.items():
        state = results[path]
        if state == "missing" and not (args.dry_run or args.check or conflicts):
            try:
                install(path)
                state = status(path)
            except OSError as exc:
                state = "could not install (" + (exc.strerror or str(exc)) + ")"
        print(f"{', '.join(clients)} | {state} | {path}")
        if state not in ("verified", "source"):
            failed = True
    if conflicts:
        print("An existing copy differs. No files were changed. Inspect it before installing.", file=sys.stderr)
        return 1
    if args.dry_run:
        return 0
    if failed:
        return 1
    print("Engineering Mentor files verified. Open a new conversation.")
    print("Codex: $engineering-mentor mentor   |   Claude Code / Antigravity: /engineering-mentor mentor")
    return 0


if __name__ == "__main__":
    sys.exit(main())
