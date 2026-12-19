#!/usr/bin/env python3
"""Create a disposable sandbox git repo with local sdlc-skills installed.

Usage:
  python3 -I test/evals/setup_sandbox.py --agent claude
  python3 -I test/evals/setup_sandbox.py --agent codex --dest /tmp/my-sandbox
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import os
import shutil
import subprocess
import sys

EVALS_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(os.path.dirname(EVALS_DIR))
FIXTURES_DIR = os.path.join(EVALS_DIR, "fixtures")
DEFAULT_OUTPUT_DIR = os.path.join(EVALS_DIR, "output")
INSTALLER_PATH = os.path.join(REPO_ROOT, "cli", "sdlc-skills.js")

GIT_ENV = {
    "GIT_AUTHOR_NAME": "Sandbox",
    "GIT_AUTHOR_EMAIL": "sandbox@example.com",
    "GIT_COMMITTER_NAME": "Sandbox",
    "GIT_COMMITTER_EMAIL": "sandbox@example.com",
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_NOSYSTEM": "1",
}


def _run_git(cwd: str, *args: str) -> None:
    env = {**os.environ, **GIT_ENV}
    proc = subprocess.run(
        ["git", *args],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {proc.stderr.strip()}")


def create_sandbox(
    agent: str = "claude",
    fixture: str = "dummy-app",
    dest: str | None = None,
    install_skills: bool = True,
    reset: bool = False,
    repo_root: str = REPO_ROOT,
    fixtures_root: str = FIXTURES_DIR,
    output_root: str = DEFAULT_OUTPUT_DIR,
) -> str:
    """Copy a fixture into a fresh git repo and install this repo's local skills."""
    fixture_path = os.path.join(fixtures_root, fixture)
    if not os.path.isdir(fixture_path):
        raise FileNotFoundError(f"Fixture directory not found: {fixture_path}")

    if dest:
        target = os.path.abspath(dest)
    else:
        target = os.path.join(output_root, f"sandbox-{fixture}")

    if os.path.exists(target) and os.listdir(target):
        if reset:
            shutil.rmtree(target)
        else:
            raise FileExistsError(
                f"Destination exists and is not empty: {target} (pass --reset to replace it)"
            )
    os.makedirs(target, exist_ok=True)

    shutil.copytree(fixture_path, target, dirs_exist_ok=True)
    _run_git(target, "init", "-q", "-b", "main")
    _run_git(target, "add", "-A")
    _run_git(target, "commit", "-q", "-m", "chore: initial sandbox fixture")

    if install_skills:
        installer = os.path.join(repo_root, "cli", "sdlc-skills.js")
        proc = subprocess.run(
            ["node", installer, "install", "--agent", agent, "--project"],
            cwd=target,
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0:
            raise RuntimeError(
                f"Skill install failed ({proc.returncode}): {(proc.stdout + proc.stderr).strip()}"
            )

    return target


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Set up a disposable sandbox repo with local sdlc-skills installed."
    )
    parser.add_argument(
        "--agent",
        default="claude",
        help="Agent id(s) passed to cli/sdlc-skills.js install (default: claude).",
    )
    parser.add_argument(
        "--fixture",
        default="dummy-app",
        help="Fixture folder under test/evals/fixtures/ (default: dummy-app).",
    )
    parser.add_argument(
        "--dest",
        default=None,
        help="Target directory (default: test/evals/output/sandbox-<fixture>).",
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Delete and recreate the destination folder if it already exists.",
    )
    parser.add_argument(
        "--no-install",
        action="store_true",
        help="Copy and initialize the fixture without running cli/sdlc-skills.js.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    target = create_sandbox(
        agent=args.agent,
        fixture=args.fixture,
        dest=args.dest,
        install_skills=not args.no_install,
        reset=args.reset,
    )
    try:
        shown = os.path.relpath(target, REPO_ROOT)
    except ValueError:
        shown = target
    if shown.startswith(".."):
        shown = target
    print(f"Sandbox ready: {shown}")
    print(f"Next: cd {shown} && {args.agent.split(',')[0]}")
    print("Try: /sdlc-grill add a search command to the TODO CLI")
    print(f"Clean up when done: rm -rf {shown}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
