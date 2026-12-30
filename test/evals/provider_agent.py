#!/usr/bin/env python3
"""Stdlib-only OpenAI-compatible tool-calling agent for sdlc-skills evals.

Reads AI_PROVIDER_API_KEY, AI_PROVIDER_URL, and AI_PROVIDER_MODEL from the
environment and runs a bounded tool-calling loop (read_file, write_file,
run_command) in the current working directory. Never prints or logs
AI_PROVIDER_API_KEY.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from typing import Any, Callable
import urllib.error
import urllib.request

REQUIRED_ENV_VARS = (
    "AI_PROVIDER_API_KEY",
    "AI_PROVIDER_URL",
    "AI_PROVIDER_MODEL",
)

TOOLS: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read a UTF-8 text file relative to the repository root.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Relative file path."}
                },
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Write UTF-8 text to a file relative to the repository root.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Relative file path."},
                    "content": {"type": "string", "description": "Full file content."},
                },
                "required": ["path", "content"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "run_command",
            "description": "Run a shell command inside the repository root.",
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {"type": "string", "description": "Shell command to run."}
                },
                "required": ["command"],
            },
        },
    },
]


def _resolve_workspace_path(cwd: str, rel_path: str) -> str:
    root = os.path.realpath(cwd)
    target = os.path.realpath(os.path.join(root, rel_path))
    if target != root and not target.startswith(root + os.sep):
        raise ValueError(f"Path escapes workspace: {rel_path}")
    return target


def _redact(text: str, secret: str) -> str:
    if secret:
        return text.replace(secret, "[REDACTED]")
    return text


def command_env(cwd: str, env: dict[str, str] | None = None) -> dict[str, str]:
    """Return the environment for agent commands: no provider settings and no pointer to the CI checkout."""
    source = os.environ if env is None else env
    hidden = ("AI_PROVIDER_", "GITHUB_", "RUNNER_")
    kept = {k: v for k, v in source.items() if not k.startswith(hidden) and k != "OLDPWD"}
    kept["PWD"] = cwd
    return kept


def execute_tool(name: str, arguments: dict[str, object], cwd: str) -> str:
    """Execute one workspace-scoped tool call (read_file, write_file, run_command)."""
    if name == "read_file":
        rel_path = str(arguments.get("path", ""))
        target = _resolve_workspace_path(cwd, rel_path)
        if not os.path.isfile(target):
            return f"ERROR: file not found: {rel_path}"
        with open(target, "r", encoding="utf-8", errors="replace") as fh:
            return fh.read()

    if name == "write_file":
        rel_path = str(arguments.get("path", ""))
        content = str(arguments.get("content", ""))
        target = _resolve_workspace_path(cwd, rel_path)
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "w", encoding="utf-8") as fh:
            fh.write(content)
        return f"OK: wrote {rel_path} ({len(content)} bytes)"

    if name == "run_command":
        command = str(arguments.get("command", ""))
        proc = subprocess.run(
            command,
            shell=True,
            cwd=cwd,
            env=command_env(cwd),
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
        out = proc.stdout
        if proc.stderr:
            out += ("\n" if out else "") + proc.stderr
        return f"exit_code={proc.returncode}\n{out}"[:16000]

    return f"ERROR: unknown tool: {name}"


def _list_installed_skills(cwd: str) -> list[str]:
    for rel in (".agents/skills", ".claude/skills"):
        folder = os.path.join(cwd, rel)
        if os.path.isdir(folder):
            return sorted(
                d for d in os.listdir(folder)
                if os.path.isfile(os.path.join(folder, d, "SKILL.md"))
            )
    return []


def _http_post_json(
    url: str,
    api_key: str,
    payload: dict[str, Any],
    timeout: int = 120,
) -> dict[str, Any]:
    endpoint = url.rstrip("/") + "/chat/completions"
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        endpoint,
        data=body,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:500]
        raise RuntimeError(
            _redact(f"Provider HTTP {exc.code}: {detail}", api_key)
        ) from None
    except urllib.error.URLError as exc:
        raise RuntimeError(
            _redact(f"Provider request failed: {exc.reason}", api_key)
        ) from None


DEFAULT_MAX_TURNS = 40


def _format_tool_trace(tool_calls: list[dict[str, Any]]) -> str:
    parts: list[str] = []
    for call in tool_calls:
        func = call.get("function") or {}
        name = str(func.get("name", "?"))
        raw_args = func.get("arguments", "{}")
        detail = ""
        try:
            args = json.loads(raw_args) if isinstance(raw_args, str) else dict(raw_args)
            if name in ("read_file", "write_file") and "path" in args:
                detail = str(args["path"])
            elif name == "run_command" and "command" in args:
                detail = str(args["command"]).splitlines()[0][:80]
        except Exception:
            detail = ""
        parts.append(f"{name}({detail})" if detail else f"{name}()")
    return ", ".join(parts)


def run_agent_loop(
    prompt: str,
    cwd: str,
    api_key: str,
    base_url: str,
    model: str,
    max_turns: int = DEFAULT_MAX_TURNS,
    transport: Callable[[dict[str, Any]], dict[str, Any]] | None = None,
) -> str:
    """Run an OpenAI-compatible tool-calling loop and return final assistant text."""
    skills = _list_installed_skills(cwd)
    skills_hint = (
        "Installed skills are under .agents/skills/<name>/SKILL.md: "
        + ", ".join(skills)
        + ". Read the relevant SKILL.md and its references before acting."
        if skills
        else "Inspect the repository files before acting."
    )
    messages: list[dict[str, Any]] = [
        {
            "role": "system",
            "content": (
                "You are a coding agent working in a local git repository. "
                f"{skills_hint} "
                "Batch independent read_file or run_command tool calls in parallel when possible."
            ),
        },
        {"role": "user", "content": prompt},
    ]

    send = transport or (lambda payload: _http_post_json(base_url, api_key, payload))
    trace: list[str] = []
    start = time.monotonic()

    for turn in range(1, max_turns + 1):
        payload: dict[str, Any] = {
            "model": model,
            "messages": messages,
            "tools": TOOLS,
        }
        response = send(payload)
        choices = response.get("choices") or []
        if not choices:
            raise RuntimeError("Provider returned no choices")
        message = choices[0].get("message") or {}
        tool_calls = message.get("tool_calls") or []
        if not tool_calls:
            return _redact(str(message.get("content") or ""), api_key)

        trace.append(f"turn {turn}: {_redact(_format_tool_trace(tool_calls), api_key)}")
        # Written before the tools run, so a scenario that times out still shows its last step.
        print(f"[{time.monotonic() - start:.0f}s] {trace[-1]}", file=sys.stderr, flush=True)
        messages.append(message)
        for call in tool_calls:
            func = call.get("function") or {}
            tool_name = str(func.get("name", ""))
            raw_args = func.get("arguments", "{}")
            try:
                args = json.loads(raw_args) if isinstance(raw_args, str) else dict(raw_args)
            except ValueError as exc:
                output = f"ERROR: invalid JSON arguments: {exc}"
            else:
                try:
                    output = execute_tool(tool_name, args, cwd)
                except Exception as exc:
                    output = f"ERROR: {exc}"
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": str(call.get("id", "")),
                    "content": _redact(output, api_key),
                }
            )

    summary = "\n".join(trace[-10:])
    raise RuntimeError(
        f"Provider agent exceeded max turns ({max_turns})\nLast turns:\n{summary}"
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run one OpenAI-compatible agent turn loop in the current directory."
    )
    parser.add_argument("--prompt-file", required=True, help="File containing the prompt.")
    parser.add_argument(
        "--max-turns",
        type=int,
        default=DEFAULT_MAX_TURNS,
        help="Maximum tool turns.",
    )
    args = parser.parse_args(argv)

    missing = [name for name in REQUIRED_ENV_VARS if not os.environ.get(name, "").strip()]
    if missing:
        sys.stderr.write(
            "Missing required environment variable(s): " + ", ".join(missing) + "\n"
        )
        return 2

    api_key = os.environ["AI_PROVIDER_API_KEY"].strip()
    base_url = os.environ["AI_PROVIDER_URL"].strip()
    model = os.environ["AI_PROVIDER_MODEL"].strip()

    with open(args.prompt_file, "r", encoding="utf-8") as fh:
        prompt = fh.read()

    try:
        output = run_agent_loop(
            prompt=prompt,
            cwd=os.getcwd(),
            api_key=api_key,
            base_url=base_url,
            model=model,
            max_turns=args.max_turns,
        )
    except Exception as exc:
        sys.stderr.write(_redact(str(exc), api_key) + "\n")
        return 1

    sys.stdout.write(output)
    if output and not output.endswith("\n"):
        sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
