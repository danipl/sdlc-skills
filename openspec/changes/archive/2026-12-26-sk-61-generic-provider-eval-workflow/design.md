# Design

## Context

This change builds on SK-57 (which adds skill auto-installation and `--skill`/`--tag` CLI filters to `test/evals/run_evals.py`). Because `run_evals.py` must stay stdlib-only and run identically on local machines and GitHub Actions `ubuntu-latest` runners without installing vendor CLIs, a small stdlib OpenAI-compatible tool-calling loop (`test/evals/provider_agent.py`) executes the agent turns via `urllib.request` against `$AI_PROVIDER_URL/chat/completions`.

## Goals / Non-Goals

**Goals:**
- Support `--backend provider` in `test/evals/run_evals.py` using only `AI_PROVIDER_API_KEY`, `AI_PROVIDER_URL`, and `AI_PROVIDER_MODEL`.
- Never log, print, or persist `AI_PROVIDER_API_KEY` in `result.json`, `stdout.txt`, or `stderr.txt`.
- Provide a manual-only `.github/workflows/evals.yml` (`workflow_dispatch`, `environment: evals`, `if: always()` artifact upload) running the exact same `run_evals.py` script.
- Unit-test env validation, command resolution, and provider agent tool execution completely offline.

**Non-Goals:**
- Modifying `.github/workflows/checks.yml` or adding automatic PR/push triggers.
- Hardcoding vendor URLs or model IDs in Python code.

## Layer-by-Layer Changes

### 1. TEST (`test/evals/`, `test/python/test_evals.py`)
- `test/evals/provider_agent.py` (new, stdlib-only):
  - Reads `AI_PROVIDER_API_KEY`, `AI_PROVIDER_URL`, and `AI_PROVIDER_MODEL` from environment variables.
  - Exposes three workspace-scoped tools to the OpenAI-compatible `/chat/completions` API: `read_file`, `write_file`, and `run_command`.
  - Prints the final assistant message to stdout and exits 0; exits non-zero with a sanitized message on error.
- `test/evals/run_evals.py`:
  - Add `"provider"` to `PRESET_COMMANDS` invoking `[sys.executable, "-I", PROVIDER_AGENT_PATH, "--prompt-file", "{prompt_file}"]`.
  - Add `validate_provider_env(env=None)` called before running scenarios when `backend == "provider"` and `cmd_template is None`.
  - Map `backend == "provider"` to `claude,codex` skill installation so skills are available under `.agents/skills/`.
- `test/evals/README.md`: document local `AI_PROVIDER_*` usage and GitHub Actions `evals` environment setup (with an OpenRouter example).
- `test/python/test_evals.py`: add offline unit tests for `validate_provider_env`, `resolve_command("provider", ...)`, `provider_agent.py` tool dispatch with a mock HTTP server or patched transport, and verify `AI_PROVIDER_API_KEY` never appears in saved outputs.

### 2. INFRA (`.github/workflows/evals.yml`)
- Manual-only `on: workflow_dispatch` with inputs `skill`, `tag` (default `smoke`), `model`, and `timeout`.
- Job uses `environment: evals`, checks out repo, sets up Python and Node, installs PyYAML, runs `python3 -I test/evals/run_evals.py --backend provider ...`, and uploads `test/evals/output/` with `if: always()`.

## Design Review

### Code paths

```mermaid
flowchart LR
    GHA[".github/workflows/evals.yml"]:::new --> CLI["main (test/evals/run_evals.py)"]:::changed
    CLI --> Val["validate_provider_env (test/evals/run_evals.py)"]:::new
    CLI --> Run["run_scenario (test/evals/run_evals.py)"]:::changed
    Run --> Agent["main (test/evals/provider_agent.py)"]:::new
    Agent --> API["OpenAI-compatible /chat/completions"]
    Agent --> Tools["execute_tool (test/evals/provider_agent.py)"]:::new
    Run --> Out["write_outputs (test/evals/run_evals.py)"]

    classDef new fill:#d4edda,stroke:#28a745
    classDef changed fill:#fff3cd,stroke:#d39e00
```

```text
1. Run provider backend (happy path): evals.yml [NEW] → main [CHANGED] → validate_provider_env [NEW] → run_scenario [CHANGED] → provider_agent.main [NEW] → /chat/completions → execute_tool [NEW] → write_outputs
2. Missing AI_PROVIDER_* env var: main [CHANGED] → validate_provider_env [NEW] → prints clear error and exits non-zero before creating temp workspaces
3. API error or timeout: provider_agent.main [NEW] → exits non-zero with sanitized stderr (never logging AI_PROVIDER_API_KEY) → run_scenario [CHANGED] → status ERROR/TIMEOUT
```

### State machines

N/A — no state machine is added or changed.

### Interfaces and implementations

| Interface | Where | Status | Implementations | Callers |
| :--- | :--- | :--- | :--- | :--- |
| `validate_provider_env` | `test/evals/run_evals.py` | New | `validate_provider_env` function (new) | `main`, `test/python/test_evals.py` |
| `PRESET_COMMANDS` | `test/evals/run_evals.py:30` | Changed | `dict[str, list[str]]` (adds `"provider"`) | `resolve_command`, `parse_args` |
| `execute_tool` | `test/evals/provider_agent.py` | New | `execute_tool` function (new) | `run_agent_loop`, `test/python/test_evals.py` |

#### `validate_provider_env` (new)
```python
def validate_provider_env(env: dict[str, str] | None = None) -> None:
    """Raise ValueError listing any missing AI_PROVIDER_* variables."""
```

#### `PRESET_COMMANDS` (changed)
```diff
 PRESET_COMMANDS: dict[str, list[str]] = {
     "claude": ["claude", "-p", "{prompt}"],
     "codex": ["codex", "exec", "{prompt}"],
+    "provider": [sys.executable, "-I", PROVIDER_AGENT_PATH, "--prompt-file", "{prompt_file}"],
 }
```

#### `execute_tool` (new)
```python
def execute_tool(name: str, arguments: dict[str, object], cwd: str) -> str:
    """Execute one workspace-scoped tool call (read_file, write_file, run_command)."""
```

### SOLID and patterns

| Rule | Result | Evidence |
| :--- | :--- | :--- |
| S | Holds | `run_evals.py` owns orchestration and assertions; `provider_agent.py` owns the OpenAI-compatible tool loop |
| O | Holds | Adding `"provider"` extends `PRESET_COMMANDS` without altering `claude` or `codex` paths |
| L | N/A — no inheritance hierarchy or interface substitution | — |
| I | Holds | `provider_agent.py` uses the same CLI subprocess contract (`--prompt-file {prompt_file}`) as any custom agent |
| D | Holds | `provider_agent.py` accepts a transport callable for offline unit tests without network calls |

**Patterns:** Adapter — `provider_agent.py` adapts any OpenAI-compatible HTTP endpoint to the CLI subprocess interface expected by `run_evals.py`.

### Reuse

| New structure | Existing candidates (how you searched) | Decision | Reason |
| :--- | :--- | :--- | :--- |
| `provider_agent.py` | none (listed `test/evals/` and `skills/*/scripts/`) | New | No stdlib OpenAI-compatible client exists in the repo |
| `evals.yml` | `.github/workflows/checks.yml` (read file) | New | Separate manual-only workflow so `checks.yml` stays completely LLM-free |

### Blast radius

| Area | Dependents | Tests | Risk | Mitigation |
| :--- | :--- | :--- | :--- | :--- |
| `PRESET_COMMANDS` in `test/evals/run_evals.py` | `resolve_command`, `parse_args`, `test/python/test_evals.py` | `test/python/test_evals.py` | Low | Additive `"provider"` entry; existing `"claude"` and `"codex"` presets are unchanged |
| `AI_PROVIDER_API_KEY` handling | `provider_agent.py`, `run_evals.py`, `.github/workflows/evals.yml` | `test/python/test_evals.py` | High | Task 2.2: unit-test that `AI_PROVIDER_API_KEY` is never written to `result.json`, `stdout.txt`, or `stderr.txt` |

**Outside this repository:** GitHub Actions repository settings require creating the `evals` environment with `AI_PROVIDER_API_KEY` (secret) and `AI_PROVIDER_URL` / `AI_PROVIDER_MODEL` (vars or secrets) before manually triggering `evals.yml`.

## Decisions

- **Ticket decision 1 (Epic 5 — Project invariants):** Keep `.github/workflows/checks.yml` completely LLM-free; live LLM runs in CI are manual-only (`workflow_dispatch`).
- **Ticket decision 2 (Epic 10 — Generic AI provider and manual CI):** Use generic env vars (`AI_PROVIDER_API_KEY`, `AI_PROVIDER_URL`, `AI_PROVIDER_MODEL`) so the exact same eval scripts run locally and in GitHub Actions.
- **Built-in stdlib provider agent:** Implement `test/evals/provider_agent.py` using Python stdlib (`urllib.request`) so `--backend provider` works directly locally and in GitHub Actions without installing third-party CLIs or pip packages.

## Risks / Trade-offs

- **Secret leakage in logs or `result.json`** → Never pass `AI_PROVIDER_API_KEY` as a CLI argument (only via environment variable), and sanitize error messages before printing to stderr.
- **Runaway tool loops** → Cap max turns in `provider_agent.py` (default 20) in addition to `run_evals.py`'s per-scenario subprocess timeout.

## Open Questions

None.
