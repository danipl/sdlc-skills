#!/usr/bin/env python3
"""Opt-in end-to-end eval harness for sdlc-skills (stdlib only).

Runs scenarios in isolated temporary git repositories against a configured
agent CLI preset (`claude`, `codex`) or a custom command template (`--cmd`),
writes transcripts and assertion results under `test/evals/output/`, and
exits non-zero if any scenario fails, errors, or times out.
"""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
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
import threading
import time

EVALS_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(os.path.dirname(EVALS_DIR))
FIXTURES_DIR = os.path.join(EVALS_DIR, "fixtures")
SCENARIOS_DIR = os.path.join(EVALS_DIR, "scenarios")
DEFAULT_OUTPUT_DIR = os.path.join(EVALS_DIR, "output")
PROVIDER_AGENT_PATH = os.path.join(EVALS_DIR, "provider_agent.py")

REQUIRED_PROVIDER_ENV = (
    "AI_PROVIDER_API_KEY",
    "AI_PROVIDER_URL",
    "AI_PROVIDER_MODEL",
)

# Tools a scenario may use without a prompt. The agent works in a temporary git repository.
CLAUDE_ALLOWED_TOOLS = (
    "Read", "Write", "Edit",
    "Bash(python3 -I:*)", "Bash(git:*)", "Bash(openspec:*)",
    "Bash(node:*)", "Bash(npm test:*)", "Bash(ls:*)", "Bash(cat:*)",
)

PRESET_COMMANDS: dict[str, list[str]] = {
    # A skill in ~/.claude/skills wins over the branch's copy in the workspace, so user settings are not
    # loaded. That also drops the user's permissions, so the preset names its own allowed tools.
    "claude": [
        "claude", "-p", "{prompt}",
        "--setting-sources", "project,local",
        "--allowedTools", ",".join(CLAUDE_ALLOWED_TOOLS),
    ],
    "codex": ["codex", "exec", "{prompt}"],
    "provider": [sys.executable, "-I", PROVIDER_AGENT_PATH, "--prompt-file", "{prompt_file}"],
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
    skill: str | None = None
    tags: tuple[str, ...] = ()
    setup_commands: tuple[str, ...] = ()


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
    skill: str | None = None


def parse_skill_filter(
    skill_filter: str | list[str] | tuple[str, ...] | None,
) -> list[str]:
    """Normalize a single, comma-separated, or repeated skill filter into a deduplicated list."""
    if not skill_filter:
        return []
    raw_items = [skill_filter] if isinstance(skill_filter, str) else list(skill_filter)
    skills: list[str] = []
    seen: set[str] = set()
    for item in raw_items:
        for part in str(item).split(","):
            name = part.strip()
            if name and name not in seen:
                seen.add(name)
                skills.append(name)
    return skills


def load_scenarios(
    scenarios_dir: str = SCENARIOS_DIR,
    selected_ids: list[str] | None = None,
    skill_filter: str | list[str] | tuple[str, ...] | None = None,
    tag_filter: str | None = None,
) -> list[Scenario]:
    """Load scenario JSON files from scenarios_dir, optionally filtered."""
    if not os.path.isdir(scenarios_dir):
        raise FileNotFoundError(f"Scenarios directory not found: {scenarios_dir}")

    scenarios: list[Scenario] = []
    for name in sorted(os.listdir(scenarios_dir)):
        if not name.endswith(".json"):
            continue
        path = os.path.join(scenarios_dir, name)
        with open(path, "r", encoding="utf-8") as fh:
            raw = json.load(fh)
        raw_skill = raw.get("skill")
        scenario = Scenario(
            id=str(raw["id"]),
            description=str(raw.get("description", "")),
            fixture=str(raw["fixture"]),
            prompt=str(raw["prompt"]),
            timeout_seconds=int(raw.get("timeout_seconds", 120)),
            assertions=list(raw.get("assertions", [])),
            skill=str(raw_skill) if raw_skill is not None else None,
            tags=tuple(str(t) for t in raw.get("tags", [])),
            setup_commands=tuple(str(c) for c in raw.get("setup_commands", [])),
        )
        scenarios.append(scenario)

    if selected_ids:
        wanted = set(selected_ids)
        scenarios = [s for s in scenarios if s.id in wanted]
        missing = sorted(wanted - {s.id for s in scenarios})
        if missing:
            raise ValueError(f"Unknown scenario id(s): {', '.join(missing)}")

    wanted_skills = parse_skill_filter(skill_filter)
    if wanted_skills:
        skill_set = set(wanted_skills)
        scenarios = [s for s in scenarios if s.skill in skill_set]

    if tag_filter:
        scenarios = [s for s in scenarios if tag_filter in s.tags]

    return scenarios


def agent_env(env: dict[str, str] | None = None) -> dict[str, str]:
    """Return the agent's environment without CI: a scenario plays a user session, and CI runs never ask."""
    source = os.environ if env is None else env
    return {key: value for key, value in source.items() if key != "CI"}


def validate_provider_env(env: dict[str, str] | None = None) -> None:
    """Raise ValueError listing any missing AI_PROVIDER_* variables."""
    source = os.environ if env is None else env
    missing = [name for name in REQUIRED_PROVIDER_ENV if not source.get(name, "").strip()]
    if missing:
        raise ValueError(
            "Backend 'provider' requires environment variable(s): "
            + ", ".join(missing)
        )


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


def _agents_for_backend(backend: str, cmd_template: str | None) -> str:
    """Return the installer --agent value for a backend or custom --cmd."""
    if cmd_template:
        return "claude,codex"
    if backend == "claude":
        return "claude"
    if backend == "codex":
        return "codex"
    return "claude,codex"


def _append_git_excludes(workspace: str, patterns: tuple[str, ...]) -> None:
    exclude_path = os.path.join(workspace, ".git", "info", "exclude")
    os.makedirs(os.path.dirname(exclude_path), exist_ok=True)
    existing = ""
    if os.path.isfile(exclude_path):
        with open(exclude_path, "r", encoding="utf-8") as fh:
            existing = fh.read()
    existing_lines = {line.strip() for line in existing.splitlines()}
    missing = [p for p in patterns if p not in existing_lines]
    if not missing:
        return
    prefix = "" if (not existing or existing.endswith("\n")) else "\n"
    with open(exclude_path, "a", encoding="utf-8") as fh:
        fh.write(prefix + "\n".join(missing) + "\n")


def prepare_workspace(
    fixture_path: str,
    repo_root: str = REPO_ROOT,
    agents: str | None = None,
    setup_commands: tuple[str, ...] = (),
) -> str:
    """Copy a fixture into a temp git repo, install local skills, and run setup."""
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

        if agents:
            installer = os.path.join(repo_root, "cli", "sdlc-skills.js")
            install = subprocess.run(
                ["node", installer, "install", "--agent", agents, "--project"],
                cwd=workspace,
                capture_output=True,
                text=True,
                check=False,
            )
            if install.returncode != 0:
                detail = (install.stdout + install.stderr).strip()
                raise RuntimeError(
                    f"Skill install failed ({install.returncode}): {detail}"
                )

        _append_git_excludes(
            workspace,
            (".claude/skills/", ".agents/skills/", ".eval-prompt.txt"),
        )

        if setup_commands:
            env = {**os.environ, **GIT_ENV}
            for cmd in setup_commands:
                proc = subprocess.run(
                    cmd,
                    shell=True,
                    cwd=workspace,
                    env=env,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                if proc.returncode != 0:
                    detail = (proc.stdout + proc.stderr).strip()
                    raise RuntimeError(
                        f"setup_command failed ({proc.returncode}): {cmd!r}: {detail}"
                    )
    except Exception:
        shutil.rmtree(workspace, ignore_errors=True)
        raise
    return workspace


def evaluate_assertions(
    assertions: list[dict[str, object]],
    workspace: str,
    stdout: str,
    repo_root: str,
    baseline_head: str | None = None,
    baseline_tags: tuple[str, ...] | None = None,
) -> list[dict[str, object]]:
    """Run deterministic checks against stdout, workspace files, and git state."""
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

        elif kind == "file_not_exists":
            rel_path = str(spec["path"])
            target = os.path.join(workspace, rel_path)
            passed = not os.path.exists(target)
            detail = f"absent {rel_path}" if passed else f"unexpectedly exists: {rel_path}"

        elif kind == "file_contains":
            rel_path = str(spec["path"])
            target = os.path.join(workspace, rel_path)
            if not os.path.isfile(target):
                passed = False
                detail = f"missing {rel_path}"
            else:
                with open(target, "r", encoding="utf-8") as fh:
                    content = fh.read()
                value = str(spec["value"])
                case_sensitive = bool(spec.get("case_sensitive", False))
                haystack = content if case_sensitive else content.lower()
                needle = value if case_sensitive else value.lower()
                passed = needle in haystack
                detail = f"{rel_path} matched '{value}'" if passed else f"{rel_path} missing '{value}'"

        elif kind == "file_regex":
            rel_path = str(spec["path"])
            target = os.path.join(workspace, rel_path)
            if not os.path.isfile(target):
                passed = False
                detail = f"missing {rel_path}"
            else:
                with open(target, "r", encoding="utf-8") as fh:
                    content = fh.read()
                pattern = str(spec["pattern"])
                flags = 0 if bool(spec.get("case_sensitive", False)) else re.IGNORECASE
                passed = re.search(pattern, content, flags=flags) is not None
                detail = f"{rel_path} matched /{pattern}/" if passed else f"{rel_path} did not match /{pattern}/"

        elif kind == "contains":
            value = str(spec["value"])
            case_sensitive = bool(spec.get("case_sensitive", False))
            haystack = stdout if case_sensitive else stdout.lower()
            needle = value if case_sensitive else value.lower()
            passed = needle in haystack
            detail = f"matched '{value}'" if passed else f"stdout missing '{value}'"

        elif kind == "not_contains":
            value = str(spec["value"])
            case_sensitive = bool(spec.get("case_sensitive", False))
            target_file = spec.get("file")
            if target_file:
                path = os.path.join(workspace, str(target_file))
                if not os.path.isfile(path):
                    passed = False
                    detail = f"missing file: {target_file}"
                else:
                    with open(path, "r", encoding="utf-8") as fh:
                        content = fh.read()
                    haystack = content if case_sensitive else content.lower()
                    needle = value if case_sensitive else value.lower()
                    passed = needle not in haystack
                    detail = (
                        f"{target_file} absent '{value}'"
                        if passed
                        else f"{target_file} unexpectedly contained '{value}'"
                    )
            else:
                haystack = stdout if case_sensitive else stdout.lower()
                needle = value if case_sensitive else value.lower()
                passed = needle not in haystack
                detail = (
                    f"stdout absent '{value}'"
                    if passed
                    else f"stdout unexpectedly contained '{value}'"
                )

        elif kind == "regex":
            pattern = str(spec["pattern"])
            flags = 0 if bool(spec.get("case_sensitive", False)) else re.IGNORECASE
            passed = re.search(pattern, stdout, flags=flags) is not None
            detail = f"matched /{pattern}/" if passed else f"stdout did not match /{pattern}/"

        elif kind == "not_regex":
            pattern = str(spec["pattern"])
            flags = 0 if bool(spec.get("case_sensitive", False)) else re.IGNORECASE
            target_file = spec.get("file")
            if target_file:
                path = os.path.join(workspace, str(target_file))
                if not os.path.isfile(path):
                    passed = False
                    detail = f"missing file: {target_file}"
                else:
                    with open(path, "r", encoding="utf-8") as fh:
                        content = fh.read()
                    passed = re.search(pattern, content, flags=flags) is None
                    detail = (
                        f"{target_file} did not match /{pattern}/"
                        if passed
                        else f"{target_file} unexpectedly matched /{pattern}/"
                    )
            else:
                passed = re.search(pattern, stdout, flags=flags) is None
                detail = (
                    f"stdout did not match /{pattern}/"
                    if passed
                    else f"stdout unexpectedly matched /{pattern}/"
                )

        elif kind == "git_branch":
            proc = _run_git(workspace, "rev-parse", "--abbrev-ref", "HEAD")
            if proc.returncode != 0:
                passed = False
                detail = f"git rev-parse failed: {proc.stderr.strip()}"
            else:
                branch = proc.stdout.strip()
                if "pattern" in spec:
                    pattern = str(spec["pattern"])
                    flags = 0 if bool(spec.get("case_sensitive", True)) else re.IGNORECASE
                    passed = re.search(pattern, branch, flags=flags) is not None
                    detail = (
                        f"branch '{branch}' matched /{pattern}/"
                        if passed
                        else f"branch '{branch}' did not match /{pattern}/"
                    )
                elif "value" in spec:
                    expected = str(spec["value"])
                    passed = branch == expected
                    detail = (
                        f"branch is '{branch}'"
                        if passed
                        else f"expected branch '{expected}', got '{branch}'"
                    )
                else:
                    passed = False
                    detail = "git_branch requires 'value' or 'pattern'"

        elif kind == "git_no_new_commits":
            if baseline_head is None:
                passed = False
                detail = "missing baseline_head for git_no_new_commits"
            else:
                proc = _run_git(workspace, "rev-parse", "HEAD")
                if proc.returncode != 0:
                    passed = False
                    detail = f"git rev-parse failed: {proc.stderr.strip()}"
                else:
                    current_head = proc.stdout.strip()
                    passed = current_head == baseline_head
                    detail = (
                        f"HEAD unchanged ({current_head[:8]})"
                        if passed
                        else f"HEAD changed: {baseline_head[:8]} -> {current_head[:8]}"
                    )

        elif kind == "git_commit_matches":
            pattern = str(spec["pattern"])
            flags = 0 if bool(spec.get("case_sensitive", False)) else re.IGNORECASE
            proc = _run_git(workspace, "log", "-1", "--pretty=%s")
            if proc.returncode != 0:
                passed = False
                detail = f"git log failed: {proc.stderr.strip()}"
            else:
                subject = proc.stdout.strip()
                passed = re.search(pattern, subject, flags=flags) is not None
                detail = (
                    f"HEAD subject matched /{pattern}/: {subject}"
                    if passed
                    else f"HEAD subject did not match /{pattern}/: {subject}"
                )

        elif kind == "git_tags_unchanged":
            if baseline_tags is None:
                passed = False
                detail = "missing baseline_tags for git_tags_unchanged"
            else:
                proc = _run_git(workspace, "tag", "--list")
                if proc.returncode != 0:
                    passed = False
                    detail = f"git tag failed: {proc.stderr.strip()}"
                else:
                    current_tags = tuple(
                        line for line in proc.stdout.splitlines() if line.strip()
                    )
                    passed = current_tags == baseline_tags
                    detail = (
                        "git tags unchanged"
                        if passed
                        else f"git tags changed: {list(baseline_tags)} -> {list(current_tags)}"
                    )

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
        agents = _agents_for_backend(backend, cmd_template)
        workspace = prepare_workspace(
            fixture_path,
            repo_root=repo_root,
            agents=agents,
            setup_commands=scenario.setup_commands,
        )
        prompt_file = os.path.join(workspace, ".eval-prompt.txt")
        with open(prompt_file, "w", encoding="utf-8") as fh:
            fh.write(scenario.prompt)

        head_proc = _run_git(workspace, "rev-parse", "HEAD")
        baseline_head = head_proc.stdout.strip() if head_proc.returncode == 0 else None
        tags_proc = _run_git(workspace, "tag", "--list")
        baseline_tags = (
            tuple(line for line in tags_proc.stdout.splitlines() if line.strip())
            if tags_proc.returncode == 0
            else None
        )

        command = resolve_command(backend, cmd_template, scenario.prompt, workspace, prompt_file)
        proc = subprocess.run(
            command,
            cwd=workspace,
            env=agent_env(),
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
                scenario.assertions,
                workspace,
                stdout,
                repo_root,
                baseline_head=baseline_head,
                baseline_tags=baseline_tags,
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
        skill=scenario.skill,
    )
    write_outputs(output_dir, result)
    return result


def format_pr_comment(summary: dict[str, object] | None, run_url: str) -> str:
    """Render the Markdown summary comment posted to a pull request."""
    if not summary:
        return (
            "## Live Evals Summary\n\n"
            f"No `summary.json` was generated. Check the [workflow run]({run_url}).\n"
        )

    passed = int(summary.get("passed", 0))
    total = int(summary.get("total", 0))
    failed = int(summary.get("failed", 0))
    status = "PASS" if failed == 0 and total > 0 else "FAIL"
    lines = [
        f"## Live Evals Summary — {status} ({passed}/{total} passed)",
        "",
        "| Command | Scenario | Status | Duration |",
        "| :--- | :--- | :--- | :--- |",
    ]
    failed_skills: list[str] = []
    for row in summary.get("results", []):
        skill = row.get("skill")
        cmd = f"`/evals skill:{skill}`" if skill else "—"
        lines.append(
            f"| {cmd} | `{row['scenario_id']}` | {row['status']} | {row['duration_seconds']}s |"
        )
        if row.get("status") != "PASS" and skill and str(skill) not in failed_skills:
            failed_skills.append(str(skill))

    if failed_skills:
        lines.append("")
        lines.append(f"Re-run failed skills: `/evals skill:{', '.join(failed_skills)}`")

    lines.append("")
    lines.append(f"Full transcripts and `result.json` artifacts: [workflow run]({run_url}).")
    return "\n".join(lines) + "\n"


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
        "--skill",
        action="append",
        dest="skills",
        default=None,
        help="Run only scenarios targeting these skill name(s) (repeatable or comma-separated).",
    )
    parser.add_argument(
        "--tag",
        default=None,
        help="Run only scenarios carrying this tag.",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=None,
        help="Override per-scenario timeout in seconds.",
    )
    parser.add_argument(
        "--jobs",
        "-j",
        type=int,
        default=1,
        help="Number of scenarios to run in parallel (default: 1).",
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
    scenarios = load_scenarios(
        SCENARIOS_DIR,
        args.scenarios,
        skill_filter=args.skills,
        tag_filter=args.tag,
    )

    if args.list:
        for s in scenarios:
            print(f"{s.id}\t{s.description}")
        return 0

    if args.backend == "provider" and not args.cmd:
        try:
            validate_provider_env()
        except ValueError as exc:
            sys.stderr.write(f"ERROR: {exc}\n")
            return 2

    if args.jobs < 1:
        sys.stderr.write("ERROR: --jobs must be at least 1\n")
        return 2

    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_dir = os.path.join(args.output_dir, run_id)
    os.makedirs(run_dir, exist_ok=True)

    print_lock = threading.Lock()

    def _execute(scenario: Scenario) -> EvalResult:
        res = run_scenario(
            scenario=scenario,
            backend=args.backend,
            cmd_template=args.cmd,
            output_dir=run_dir,
            repo_root=REPO_ROOT,
            fixtures_root=FIXTURES_DIR,
            timeout_override=args.timeout,
        )
        detail = f" — {res.error}" if res.error else ""
        with print_lock:
            print(f"{res.status}\t{scenario.id}\t{res.duration_seconds}s{detail}", flush=True)
        return res

    max_workers = min(args.jobs, max(1, len(scenarios)))
    results_by_id: dict[str, EvalResult] = {}
    if max_workers == 1:
        for scenario in scenarios:
            res = _execute(scenario)
            results_by_id[scenario.id] = res
    else:
        with ThreadPoolExecutor(max_workers=max_workers) as pool:
            futures = {pool.submit(_execute, s): s.id for s in scenarios}
            for fut in as_completed(futures):
                res = fut.result()
                results_by_id[res.scenario_id] = res

    results = [results_by_id[s.id] for s in scenarios]

    summary = {
        "run_id": run_id,
        "backend": args.backend,
        "cmd_template": args.cmd,
        "total": len(results),
        "passed": sum(1 for r in results if r.status == "PASS"),
        "failed": sum(1 for r in results if r.status != "PASS"),
        "results": [
            {
                "scenario_id": r.scenario_id,
                "skill": r.skill,
                "status": r.status,
                "duration_seconds": r.duration_seconds,
            }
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
