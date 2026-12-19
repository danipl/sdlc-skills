# Design

## Context

See `proposal.md` for motivation ([SK-48](https://github.com/danipl/sdlc-skills/issues/48)). Today:

- `.gitignore` lists `.DS_Store`, `__pycache__/`, `*.pyc`, `node_modules/`, `*.tgz`, `.agents/skills/`, and `.claude/skills/`. It does not ignore `test/evals/output/`.
- `package.json` publishes only `cli/` and `skills/` in `files`, so `test/evals/` is never packaged.
- `test/python/helpers.py` provides temporary git repo helpers for script unit tests (`test_output_lint.py`, `test_sdlc_config.py`, and others).
- `skills/sdlc-config/scripts/output_lint.py` validates report and artifact format deterministically with `--kind report|artifact|commit|pr`.
- `test/evals/` does not exist yet.

## Goals / Non-Goals

**Goals:**
- Provide a repeatable, opt-in runner under `test/evals/run_evals.py` using only the Python standard library.
- Keep all generated run outputs in `test/evals/output/` and ignored by git.
- Isolate every scenario in a fresh temporary git repository and clean it up after saving output artifacts.
- Support both built-in agent CLI presets (`claude`, `codex`) and a custom command template (`--cmd`) so maintainers are not locked to one backend.
- Verify runner behavior deterministically in CI via `test/python/test_evals.py` using a stub command.

**Non-Goals:**
- Running live agent CLIs inside `.github/workflows/checks.yml`.
- Adding LLM-as-a-judge grading or third-party Python dependencies.
- Adding a manual GitHub Actions `workflow_dispatch` workflow (deferred until release).

## Layers

| Layer | Change |
| :--- | :--- |
| SKILL | None — existing skills and gates stay unchanged |
| SCRIPT | None — `skills/*/scripts/` stay unchanged |
| CLI | None — `package.json` continues to ship only `cli/` and `skills/` |
| TEST | `.gitignore`, `test/evals/run_evals.py`, `test/evals/README.md`, `test/evals/fixtures/`, `test/evals/scenarios/`, `test/python/test_evals.py` |
| INFRA | None — `.github/workflows/checks.yml` stays unchanged |
| DOCS | None outside `test/evals/README.md` |

Paired files: neither `README.md` (`## Skills`) nor `skills/sdlc-config/SKILL.md` (`## Skill family`) changes.

Invariants:
- "Skills stay project-agnostic" holds: fixtures under `test/evals/fixtures/` use generic placeholder names and no repo-specific values.
- "A skill writes code, tickets, or specs only after an explicit approval gate" holds: no skill file is modified, and the runner operates only in a temp directory.
- "Every skill starts with Step 0" holds: no skill is added or edited.

## File changes

| File | Change |
| :--- | :--- |
| `.gitignore` | Add `test/evals/output/` |
| `test/evals/run_evals.py` | New opt-in eval runner with presets, isolated temp git repo, timeout, output logging, and deterministic assertions |
| `test/evals/README.md` | New usage guide covering presets, `--cmd`, scenario JSON format, and output directory |
| `test/evals/fixtures/no-config/README.md` | Minimal fixture repo without `.agents/sdlc.yaml` |
| `test/evals/fixtures/basic-repo/.agents/sdlc.yaml` | Minimal project-agnostic fixture config (`tracker.type: none`) |
| `test/evals/fixtures/basic-repo/README.md` | Minimal fixture README |
| `test/evals/scenarios/config-gate-missing.json` | Smoke scenario verifying the missing-config stop |
| `test/evals/scenarios/ticket-kickoff-report-lint.json` | Smoke scenario verifying `output_lint.py --kind report` on agent output |
| `test/python/test_evals.py` | Unit tests using a stub command and `git check-ignore` |

## Design Review

### Code paths

```mermaid
flowchart TD
    M["main (test/evals/run_evals.py)"]:::new --> L["load_scenarios (test/evals/run_evals.py)"]:::new
    M --> R["run_scenario (test/evals/run_evals.py)"]:::new
    R --> W["prepare_workspace (test/evals/run_evals.py)"]:::new
    R --> C["resolve_command (test/evals/run_evals.py)"]:::new
    R --> P["subprocess.run (stdlib)"]
    R --> A["evaluate_assertions (test/evals/run_evals.py)"]:::new
    A --> O["output_lint.py (skills/sdlc-config/scripts/output_lint.py)"]
    M --> S["write_outputs (test/evals/run_evals.py)"]:::new
    P -->|timeout or FileNotFoundError| E["EvalResult error status (test/evals/run_evals.py)"]:::new
    E --> S
    classDef new fill:#e6f4ea,stroke:#137333,color:#137333
    classDef changed fill:#fef7e0,stroke:#b06000,color:#b06000
```

```text
1. Run scenario (happy path): main [NEW] -> load_scenarios [NEW] -> run_scenario [NEW] -> prepare_workspace [NEW] -> resolve_command [NEW] -> subprocess.run -> evaluate_assertions [NEW] -> output_lint.py -> write_outputs [NEW]
2. Missing CLI or timeout: run_scenario [NEW] -> subprocess.run -> EvalResult error status [NEW] -> write_outputs [NEW] -> exit 1
```

### State machines

N/A — no state machine is added or changed.

### Interfaces and implementations

| Interface | Where | Status | Implementations | Callers |
| :--- | :--- | :--- | :--- | :--- |
| `Scenario` | `test/evals/run_evals.py` | New | dataclass | `load_scenarios`, `run_scenario`, `test/python/test_evals.py` |
| `EvalResult` | `test/evals/run_evals.py` | New | dataclass | `run_scenario`, `write_outputs`, `main`, `test/python/test_evals.py` |
| `resolve_command` | `test/evals/run_evals.py` | New | function | `run_scenario`, `test/python/test_evals.py` |
| `evaluate_assertions` | `test/evals/run_evals.py` | New | function | `run_scenario`, `test/python/test_evals.py` |
| `run_scenario` | `test/evals/run_evals.py` | New | function | `main`, `test/python/test_evals.py` |

#### `Scenario` (new)
```python
@dataclass(frozen=True)
class Scenario:
    """Loaded eval scenario definition from a JSON file."""
    id: str  # Unique scenario slug, also used for output subdirectory names.
    description: str  # Short human summary of what the scenario verifies.
    fixture: str  # Path relative to test/evals/fixtures/.
    prompt: str  # Prompt sent to the configured agent CLI.
    timeout_seconds: int  # Maximum runtime per scenario before termination.
    assertions: list[dict[str, object]]  # Deterministic assertion definitions.
```

#### `EvalResult` (new)
```python
@dataclass(frozen=True)
class EvalResult:
    """Result of executing one scenario and running its assertions."""
    scenario_id: str  # Scenario identifier.
    status: str  # One of: PASS, FAIL, ERROR, TIMEOUT.
    exit_code: int | None  # Subprocess exit code, or None on missing CLI / timeout.
    duration_seconds: float  # Wall-clock duration in seconds.
    command: list[str]  # Resolved argv list executed without a shell.
    stdout: str  # Captured stdout transcript.
    stderr: str  # Captured stderr log.
    error: str | None  # Error detail for ERROR or TIMEOUT results.
    assertions: list[dict[str, object]]  # Per-assertion pass/fail records.
```

#### `resolve_command` (new)
```python
def resolve_command(
    backend: str,
    cmd_template: str | None,
    prompt: str,
    cwd: str,
    prompt_file: str,
) -> list[str]:
    """Build the argv list for a preset backend or custom command template."""
```

#### `evaluate_assertions` (new)
```python
def evaluate_assertions(
    assertions: list[dict[str, object]],
    workspace: str,
    stdout: str,
    repo_root: str,
) -> list[dict[str, object]]:
    """Run deterministic checks (output_lint, git_clean, file_exists, contains, regex)."""
```

#### `run_scenario` (new)
```python
def run_scenario(
    scenario: Scenario,
    backend: str,
    cmd_template: str | None,
    output_dir: str,
    repo_root: str,
    fixtures_root: str,
    timeout_override: int | None = None,
) -> EvalResult:
    """Run one scenario in an isolated temp git repo, save outputs, and clean up."""
```

### SOLID and patterns

| Rule | Result | Evidence |
| :--- | :--- | :--- |
| S | Holds | `run_evals.py` separates workspace setup, command resolution, assertion evaluation, and output writing into small functions |
| O | Holds | New assertion checks and scenario JSON files can be added without modifying the execution loop |
| L | N/A — no class inheritance hierarchy | — |
| I | Holds | Helpers accept only the fields they need (`workspace`, `stdout`, `repo_root`) |
| D | Holds | `run_scenario` accepts any CLI backend or stub command through `resolve_command` |

**Patterns:** Template Method / Strategy via `resolve_command` presets (`claude`, `codex`, or custom `--cmd` template) and declarative assertion dicts.

### Reuse

| New structure | Existing candidates (how you searched) | Decision | Reason |
| :--- | :--- | :--- | :--- |
| `prepare_workspace` | `test/python/helpers.py` `RepoTestCase` (read file) | Reuse | `helpers.py` is `unittest.TestCase`-bound; `run_evals.py` reuses the temp git repo pattern with standalone fixture copying and `shutil.rmtree` cleanup |
| `output_lint` assertion | `skills/sdlc-config/scripts/output_lint.py` (read directory) | Reuse | Calls the existing script via `subprocess.run([sys.executable, "-I", ...])` |
| `git_clean` assertion | `git status --porcelain` (standard git CLI) | Reuse | Same check used by existing skills and tests |
| `run_evals.py` | none (listed `test/` and `test/python/`) | New | No eval runner exists in the repository |

### Blast radius

Not run — no trigger

## Decisions

- **Ticket decision 1** (Outcome & scope): Add a live agent eval runner under `test/evals/` with deterministic assertions and 2 initial smoke scenarios.
- **Ticket decision 2** (Actors & permissions): Local opt-in CLI for maintainers; no runtime changes for skill users.
- **Ticket decision 3** (Data, rules & state): Commit scenarios and fixtures in `test/evals/`; write generated outputs to `test/evals/output/` and ignore that path in `.gitignore`.
- **Ticket decision 4** (Project invariants): Leave `AGENTS.md`, `.agents/sdlc.yaml`, and all skill approval gates unchanged; keep fixtures project-agnostic.
- **Ticket decision 5** (Contracts & sync): Leave `.github/workflows/checks.yml`, `commands.test`, `test/check_skills.py`, and the paired `## Skills` catalog unchanged.
- **Ticket decision 6** (Failure modes): Fresh temp dir per scenario, per-scenario timeout, clear error on missing CLI or non-zero exit, and never touch the main working tree.
- **Ticket decision 7** (Rollout & compatibility): Additive and opt-in; `package.json` continues to ship only `cli/` and `skills/`.
- **Ticket decision 8** (Verifiability): Deterministic unit tests in `test/python/test_evals.py` using a stub command plus `git check-ignore`; manual live smoke run offered after implementation.
- **D1 — CLI backends (default):** Support `--backend claude` (`claude -p {prompt}`) and `--backend codex` (`codex exec {prompt}`) presets, plus `--cmd "<template>"` supporting `{prompt}`, `{prompt_file}`, and `{cwd}` without `shell=True`.
- **D2 — Initial smoke scenarios (default):** Start with `config-gate-missing` and `ticket-kickoff-report-lint`.
- **D3 — Scenario format:** Use JSON (Python stdlib `json`) rather than YAML so `run_evals.py` has zero third-party dependencies.

## Trade-offs

- **JSON vs YAML for scenarios:** JSON avoids requiring PyYAML to run `test/evals/run_evals.py`. The trade-off is slightly more verbose scenario files, which is acceptable for small declarative files.
- **Presets + `--cmd` template vs single hardcoded CLI:** Supporting both `claude` and `codex` presets plus a custom template adds one small `resolve_command` function and lets maintainers run with any agent CLI or a stub in tests.
- **Clean up temp workspace immediately:** Cleaning up the temp directory in a `finally` block prevents disk leaks on crashes or timeouts. All transcripts, logs, and assertion results are saved to `test/evals/output/<run-id>/<scenario-id>/` first.

## Open Questions

1. **Agent CLI backend(s) to support first** — Default in this design: presets for `claude` and `codex`, plus a configurable `--cmd` template (see D1). Confirm or change before implementation.
2. **Initial smoke scenarios** — Default in this design: `config-gate-missing` and `ticket-kickoff-report-lint` (see D2). Confirm or change before implementation.
3. **Optional manual GitHub Actions `workflow_dispatch` job** — Deferred until release (out of scope for SK-48).
