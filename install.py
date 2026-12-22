#!/usr/bin/env python3
"""Install the COURT skill into the skill directories used by AI coding agents.

The skill is a complete folder (``SKILL.md``, ``court.py``, ``jurors.json``);
this script copies the whole folder, never just the markdown.

Examples
--------
    python install.py --tool all --scope global
    python install.py --tool claude --scope project --force
    python install.py --tool codex --dest ~/.agents/skills/court
    python install.py --tool all --dry-run

Python 3.10+, standard library only.
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
SOURCE = REPO_ROOT / ".opencode" / "skills" / "court"
REQUIRED = ("SKILL.md", "court.py", "jurors.json")

# Project-relative and global locations verified against each tool's docs.
TARGETS = {
    "opencode": {
        "project": Path(".opencode") / "skills" / "court",
        "global": Path.home() / ".config" / "opencode" / "skills" / "court",
    },
    "claude": {
        "project": Path(".claude") / "skills" / "court",
        "global": Path.home() / ".claude" / "skills" / "court",
    },
    "codex": {
        "project": Path(".agents") / "skills" / "court",
        "global": Path.home() / ".agents" / "skills" / "court",
    },
}

POINTER_NOTES = {
    "gemini": (
        "Gemini CLI reads GEMINI.md. This repository ships one that imports AGENTS.md; "
        "to auto-load AGENTS.md directly, set context.fileName to "
        '["AGENTS.md", "GEMINI.md"] in .gemini/settings.json.'
    ),
    "cursor": (
        "Cursor reads AGENTS.md at the project root and .cursor/rules/*.mdc. "
        "This repository ships both; no copy is needed."
    ),
    "copilot": (
        "GitHub Copilot reads .github/copilot-instructions.md and AGENTS.md. "
        "This repository ships both; no copy is needed."
    ),
}

TOOL_CHOICES = ["opencode", "claude", "codex", "gemini", "cursor", "copilot", "all"]
IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", "*.bak*")


def fail(message: str) -> None:
    print("install: " + message, file=sys.stderr)


def source_ok() -> bool:
    if not SOURCE.is_dir():
        fail(f"cannot find the skill folder at {SOURCE}")
        return False
    missing = [name for name in REQUIRED if not (SOURCE / name).is_file()]
    if missing:
        fail(f"skill folder is incomplete, missing: {', '.join(missing)}")
        return False
    return True


def install_one(tool: str, dest: Path, force: bool, dry_run: bool) -> bool:
    dest = dest.expanduser()
    try:
        if dest.resolve() == SOURCE.resolve():
            print(f"{tool}: already the canonical skill at {SOURCE} (nothing to do)")
            return True
    except OSError:
        pass

    if dest.exists() and not force:
        fail(f"{tool}: {dest} already exists (use --force to replace it)")
        return False

    if dry_run:
        print(f"{tool}: would copy {SOURCE} -> {dest}")
        return True

    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        shutil.rmtree(dest)
    shutil.copytree(SOURCE, dest, ignore=IGNORE)
    print(f"{tool}: installed -> {dest}")
    return True


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="install.py",
        description="Install the COURT Agent Skill for one or more AI coding agents.",
    )
    parser.add_argument("--tool", choices=TOOL_CHOICES, default="all", help="target tool (default: all)")
    parser.add_argument(
        "--scope",
        choices=["project", "global"],
        default="project",
        help="project directory (relative to the current directory) or user directory (default: project)",
    )
    parser.add_argument("--dest", help="explicit destination folder (single tool only)")
    parser.add_argument("--force", action="store_true", help="replace an existing installation")
    parser.add_argument("--dry-run", action="store_true", help="print what would happen, change nothing")
    args = parser.parse_args(argv)

    if args.dest and args.tool == "all":
        fail("--dest requires a single --tool")
        return 2
    if not source_ok():
        return 1

    tools = list(TARGETS) if args.tool == "all" else [args.tool]
    ok = True
    for tool in tools:
        if tool in TARGETS:
            dest = Path(args.dest) if args.dest else (
                TARGETS[tool][args.scope] if args.scope == "global" else Path.cwd() / TARGETS[tool]["project"]
            )
            ok = install_one(tool, dest, args.force, args.dry_run) and ok
        else:
            print(f"{tool}: {POINTER_NOTES[tool]}")

    if ok and not args.dry_run:
        print("\nDone. Start a new agent session, then invoke the skill (for example /court, $court, or @court).")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
