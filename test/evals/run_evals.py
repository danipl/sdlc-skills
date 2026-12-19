#!/usr/bin/env python3
"""Opt-in end-to-end eval harness for sdlc-skills (stdlib only).

Runs scenarios in isolated temporary git repositories against a configured
agent CLI preset (`claude`, `codex`) or a custom command template (`--cmd`),
writes transcripts and assertion results under `test/evals/output/`, and
exits non-zero if any scenario fails, errors, or times out.
"""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import time

EVALS_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(os.path.dirname(EVALS_DIR))
FIXTURES_DIR = os.path.join(EVALS_DIR, "fixtures")
SCENARIOS_DIR = os.path.join(EVALS_DIR, "scenarios")
DEFAULT_OUTPUT_DIR = os.path.join(EVALS_DIR, "output")

PRESET_COMMANDS: dict[str, list[str]] = {
    "claude": ["claude", "-p", "{prompt}"],
    "codex": ["codex", "exec", "{prompt}"],
}

GIT_ENV = {
    "GIT_AUTHOR_NAME": "Eval",
    "GIT_AUTHOR_EMAIL": "eval@example.com",
    "GIT_COMMITTER_NAME": "Eval",
    "GIT_COMMITTER_EMAIL": "eval@example.com",
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_NOSYSTEM": "1",
}


@dataclass(frozen=True)
class Scenario:
    """Loaded eval scenario definition from a JSON file."""

    id: str
    description: str
    fixture: str
    prompt: str
    timeout_seconds: int
    assertions: list[dict[str, object]]


@dataclass(frozen=True)
class EvalResult:
    """Result of executing one scenario and running its assertions."""

    scenario_id: str
    status: str
    exit_code: int | None
    duration_seconds: float
    command: list[str]
    stdout: str
    stderr: str
    error: str | None
    assertions: list[dict[str, object]]


def load_scenarios(
    scenarios_dir: str = SCENARIOS_DIR,
    selected_ids: list[str] | None = None,
) -> list[Scenario]:
    """Load scenario JSON files from scenarios_dir, optionally filtered by id."""
    if not os.path.isdir(scenarios_dir):
        raise FileNotFoundError(f"Scenarios directory not found: {scenarios_dir}")

    scenarios: list[Scenario] = []
    for name in sorted(os.listdir(scenarios_dir)):
        if not name.endswith(".json"):
            continue
        path = os.path.join(scenarios_dir, name)
        with open(path, "r", encoding="utf-8") as fh:
            raw = json.load(fh)
        scenario = Scenario(
            id=str(raw["id"]),
            description=str(raw.get("description", "")),
            fixture=str(raw["fixture"]),
            prompt=str(raw["prompt"]),
            timeout_seconds=int(raw.get("timeout_seconds", 120)),
            assertions=list(raw.get("assertions", [])),
        )
        scenarios.append(scenario)

    if selected_ids:
        wanted = set(selected_ids)
        scenarios = [s for s in scenarios if s.id in wanted]
        missing = sorted(wanted - {s.id for s in scenarios})
        if missing:
            raise ValueError(f"Unknown scenario id(s): {', '.join(missing)}")

    return scenarios


def resolve_command(
    backend: str,
    cmd_template: str | None,
    prompt: str,
    cwd: str,
    prompt_file: str,
) -> list[str]:
    """Build the argv list for a preset backend or custom command template."""
    if cmd_template:
        parts = shlex.split(cmd_template)
        if not parts:
            raise ValueError("Custom --cmd template cannot be empty")
    else:
        if backend not in PRESET_COMMANDS:
            raise ValueError(
                f"Unknown backend '{backend}'. Choose from: {', '.join(sorted(PRESET_COMMANDS))}"
            )
        parts = list(PRESET_COMMANDS[backend])

    replacements = {
        "prompt": prompt,
        "cwd": cwd,
        "prompt_file": prompt_file,
    }
    return [part.format(**replacements) for part in parts]


def _run_git(cwd: str, *args: str) -> subprocess.CompletedProcess[str]:
    env = {**os.environ, **GIT_ENV}
    return subprocess.run(
        ["git", *args],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


def prepare_workspace(fixture_path: str) -> str:
    """Copy a fixture directory into a fresh temporary git repository."""
    if not os.path.isdir(fixture_path):
        raise FileNotFoundError(f"Fixture directory not found: {fixture_path}")

    workspace = os.path.realpath(tempfile.mkdtemp(prefix="sdlc-eval-"))
    try:
        shutil.copytree(fixture_path, workspace, dirs_exist_ok=True)
        init = _run_git(workspace, "init", "-q", "-b", "main")
        if init.returncode != 0:
            raise RuntimeError(f"git init failed: {init.stderr.strip()}")
        add = _run_git(workspace, "add", "-A")
        if add.returncode != 0:
            raise RuntimeError(f"git add failed: {add.stderr.strip()}")
        commit = _run_git(
            workspace, "commit", "-q", "--allow-empty", "-m", "fixture baseline"
        )
        if commit.returncode != 0:
            raise RuntimeError(f"git commit failed: {commit.stderr.strip()}")
    except Exception:
        shutil.rmtree(workspace, ignore_errors=True)
        raise
    return workspace


def evaluate_assertions(
    assertions: list[dict[str, object]],
    workspace: str,
    stdout: str,
    repo_root: str,
) -> list[dict[str, object]]:
    """Run deterministic checks (output_lint, git_clean, file_exists, contains, regex)."""
    results: list[dict[str, object]] = []
    linter_path = os.path.join(
        repo_root, "skills", "sdlc-config", "scripts", "output_lint.py"
    )

    for spec in assertions:
        kind = str(spec.get("type", ""))
        passed = False
        detail = ""

        if kind == "git_clean":
            proc = _run_git(workspace, "status", "--porcelain")
            output = proc.stdout.strip()
            passed = proc.returncode == 0 and output == ""
            detail = "working tree clean" if passed else f"dirty tree: {output or proc.stderr.strip()}"

        elif kind == "file_exists":
            rel_path = str(spec["path"])
            target = os.path.join(workspace, rel_path)
            passed = os.path.exists(target)
            detail = f"found {rel_path}" if passed else f"missing {rel_path}"

        elif kind == "contains":
            value = str(spec["value"])
            case_sensitive = bool(spec.get("case_sensitive", False))
            haystack = stdout if case_sensitive else stdout.lower()
            needle = value if case_sensitive else value.lower()
            passed = needle in haystack
            detail = f"matched '{value}'" if passed else f"stdout missing '{value}'"

        elif kind == "regex":
            pattern = str(spec["pattern"])
            flags = 0 if bool(spec.get("case_sensitive", False)) else re.IGNORECASE
            passed = re.search(pattern, stdout, flags=flags) is not None
            detail = f"matched /{pattern}/" if passed else f"stdout did not match /{pattern}/"

        elif kind == "output_lint":
            lint_kind = str(spec.get("kind", "report"))
            target_file = spec.get("file")
            if target_file:
                path = os.path.join(workspace, str(target_file))
                if not os.path.isfile(path):
                    results.append(
                        {
                            "type": kind,
                            "passed": False,
                            "detail": f"missing file for lint: {target_file}",
                        }
                    )
                    continue
                proc = subprocess.run(
                    [sys.executable, "-I", linter_path, "--kind", lint_kind, path],
                    capture_output=True,
                    text=True,
                    check=False,
                )
            else:
                proc = subprocess.run(
                    [sys.executable, "-I", linter_path, "--kind", lint_kind, "-"],
                    input=stdout,
                    capture_output=True,
                    text=True,
                    check=False,
                )
            passed = proc.returncode == 0
            combined = (proc.stdout + proc.stderr).strip()
            detail = combined.splitlines()[-1] if combined else f"exit {proc.returncode}"

        else:
            passed = False
            detail = f"unknown assertion type: {kind}"

        results.append({"type": kind, "passed": passed, "detail": detail})

    return results


def write_outputs(run_dir: str, result: EvalResult) -> str:
    """Persist transcript, stderr, and structured result JSON for one scenario."""
    scenario_dir = os.path.join(run_dir, result.scenario_id)
    os.makedirs(scenario_dir, exist_ok=True)
    with open(os.path.join(scenario_dir, "stdout.txt"), "w", encoding="utf-8") as fh:
        fh.write(result.stdout)
    with open(os.path.join(scenario_dir, "stderr.txt"), "w", encoding="utf-8") as fh:
        fh.write(result.stderr)
    with open(os.path.join(scenario_dir, "result.json"), "w", encoding="utf-8") as fh:
        json.dump(asdict(result), fh, indent=2)
        fh.write("\n")
    return scenario_dir


def run_scenario(
    scenario: Scenario,
    backend: str,
    cmd_template: str | None,
    output_dir: str,
    repo_root: str = REPO_ROOT,
    fixtures_root: str = FIXTURES_DIR,
    timeout_override: int | None = None,
) -> EvalResult:
    """Run one scenario in an isolated temp git repo, save outputs, and clean up."""
    timeout = timeout_override if timeout_override is not None else scenario.timeout_seconds
    fixture_path = os.path.join(fixtures_root, scenario.fixture)
    start = time.monotonic()
    workspace: str | None = None
    command: list[str] = []
    stdout = ""
    stderr = ""
    exit_code: int | None = None
    error: str | None = None
    assertion_results: list[dict[str, object]] = []
    status = "ERROR"

    try:
        workspace = prepare_workspace(fixture_path)
        prompt_file = os.path.join(workspace, ".eval-prompt.txt")
        with open(prompt_file, "w", encoding="utf-8") as fh:
            fh.write(scenario.prompt)
        # Keep the workspace clean if the agent inspects git status.
        _run_git(workspace, "add", ".eval-prompt.txt")
        _run_git(workspace, "commit", "-q", "-m", "add eval prompt")

        command = resolve_command(backend, cmd_template, scenario.prompt, workspace, prompt_file)
        proc = subprocess.run(
            command,
            cwd=workspace,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        stdout = proc.stdout
        stderr = proc.stderr
        exit_code = proc.returncode

        if exit_code != 0:
            status = "ERROR"
            error = f"Agent command exited with code {exit_code}"
        else:
            assertion_results = evaluate_assertions(
                scenario.assertions, workspace, stdout, repo_root
            )
            status = "PASS" if all(bool(a["passed"]) for a in assertion_results) else "FAIL"

    except subprocess.TimeoutExpired as exc:
        status = "TIMEOUT"
        stdout = exc.stdout if isinstance(exc.stdout, str) else (exc.stdout or b"").decode("utf-8", "replace")
        stderr = exc.stderr if isinstance(exc.stderr, str) else (exc.stderr or b"").decode("utf-8", "replace")
        error = f"Timed out after {timeout} seconds"
    except FileNotFoundError as exc:
        status = "ERROR"
        missing = command[0] if command else str(exc)
        error = f"Agent CLI not found: {missing}"
    except Exception as exc:
        status = "ERROR"
        error = str(exc)
    finally:
        if workspace and os.path.exists(workspace):
            shutil.rmtree(workspace, ignore_errors=True)

    duration = round(time.monotonic() - start, 3)
    result = EvalResult(
        scenario_id=scenario.id,
        status=status,
        exit_code=exit_code,
        duration_seconds=duration,
        command=command,
        stdout=stdout,
        stderr=stderr,
        error=error,
        assertions=assertion_results,
    )
    write_outputs(output_dir, result)
    return result


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run opt-in sdlc-skills eval scenarios in isolated temp git repos."
    )
    parser.add_argument(
        "--backend",
        choices=sorted(PRESET_COMMANDS),
        default="claude",
        help="Agent CLI preset to run (default: claude).",
    )
    parser.add_argument(
        "--cmd",
        default=None,
        help="Custom command template with {prompt}, {prompt_file}, and {cwd} placeholders.",
    )
    parser.add_argument(
        "--scenario",
        action="append",
        dest="scenarios",
        default=None,
        help="Scenario id to run (repeatable; default: all scenarios).",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=None,
        help="Override per-scenario timeout in seconds.",
    )
    parser.add_argument(
        "--output-dir",
        default=DEFAULT_OUTPUT_DIR,
        help="Directory for run transcripts and results (default: test/evals/output).",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List available scenarios and exit.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    scenarios = load_scenarios(SCENARIOS_DIR, args.scenarios)

    if args.list:
        for s in scenarios:
            print(f"{s.id}\t{s.description}")
        return 0

    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_dir = os.path.join(args.output_dir, run_id)
    os.makedirs(run_dir, exist_ok=True)

    results: list[EvalResult] = []
    for scenario in scenarios:
        result = run_scenario(
            scenario=scenario,
            backend=args.backend,
            cmd_template=args.cmd,
            output_dir=run_dir,
            repo_root=REPO_ROOT,
            fixtures_root=FIXTURES_DIR,
            timeout_override=args.timeout,
        )
        results.append(result)
        detail = f" — {result.error}" if result.error else ""
        print(f"{result.status}\t{scenario.id}\t{result.duration_seconds}s{detail}")

    summary = {
        "run_id": run_id,
        "backend": args.backend,
        "cmd_template": args.cmd,
        "total": len(results),
        "passed": sum(1 for r in results if r.status == "PASS"),
        "failed": sum(1 for r in results if r.status != "PASS"),
        "results": [
            {"scenario_id": r.scenario_id, "status": r.status, "duration_seconds": r.duration_seconds}
            for r in results
        ],
    }
    with open(os.path.join(run_dir, "summary.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2)
        fh.write("\n")

    print(f"Outputs written to {run_dir}")
    return 0 if summary["failed"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
