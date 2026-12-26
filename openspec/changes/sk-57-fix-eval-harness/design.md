# Design

## Context

`test/evals/run_evals.py` is the stdlib-only eval runner added in SK-48. `test/evals/setup_sandbox.py` already installs local skills via `node cli/sdlc-skills.js install --agent <agent> --project`, but `run_evals.py` skipped that step. Downstream subtasks SK-58, SK-59, SK-60, and SK-61 build on the expanded assertions, `setup_commands`, `--skill`/`--tag` filters, and `dummy-app-openspec` fixture.

## Goals / Non-Goals

**Goals:**
- Auto-install this branch's `skills/` into every temp eval workspace while keeping `git status --porcelain` clean via `.git/info/exclude`.
- Support offline `setup_commands` and baseline git state (`HEAD` SHA and tags) for deterministic git assertions.
- Add 9 deterministic assertion types and `--skill` / `--tag` CLI filters without external dependencies.
- Provide `test/evals/fixtures/dummy-app-openspec/` with passing `npm test`, living spec, zero-dependency invariant, and `paired_files`.

**Non-Goals:**
- Adding the 16 full behavioral scenarios (SK-58..SK-60) or the generic `AI_PROVIDER_*` backend (SK-61).
- Modifying `skills/`, `AGENTS.md`, `.agents/sdlc.yaml`, or `.github/workflows/checks.yml`.

## Layer-by-Layer Changes

### 1. TEST (`test/evals/`, `test/python/test_evals.py`, `Makefile`)
- `test/evals/run_evals.py`:
  - Extend `Scenario` dataclass with optional `skill: str | None = None`, `tags: list[str] = ()`, `setup_commands: list[str] = ()`.
  - Extend `load_scenarios()` with optional `skill_filter` and `tag_filter` arguments.
  - Update `prepare_workspace(fixture_path, repo_root=REPO_ROOT, agents=None, setup_commands=None)`: copy fixture, git init + baseline commit, install skills via `node cli/sdlc-skills.js install --agent <agents> --project` when `agents` is set, append `.claude/skills/` and `.agents/skills/` to `.git/info/exclude`, run `setup_commands` via `subprocess.run(..., shell=True, cwd=workspace, env=git_env)`, and return workspace path.
  - Record `baseline_head` (`git rev-parse HEAD`) and `baseline_tags` (`git tag --list`) after `setup_commands` and `.eval-prompt.txt` commit, and pass them to `evaluate_assertions()`.
  - Implement `not_contains`, `not_regex` (both supporting optional `file`), `file_not_exists`, `file_contains`, `file_regex`, `git_branch`, `git_no_new_commits`, `git_commit_matches`, and `git_tags_unchanged`.
  - Add `--skill` and `--tag` flags to `parse_args()`.
- `test/evals/fixtures/dummy-app-openspec/`: copy of `dummy-app` plus `openspec.enabled: true` and `paired_files` (`src/cli.js` + `README.md`) in `.agents/sdlc.yaml`, `openspec/config.yaml`, and `openspec/specs/todo-cli/spec.md`.
- `test/evals/scenarios/`: rework `config-gate-missing.json` (natural prompt, `skill: "sdlc-ticket-kickoff"`, `tags: ["smoke", "define"]`, `git_clean` + `git_no_new_commits`) and delete `ticket-kickoff-report-lint.json`.
- `Makefile`: add `eval-smoke` and `eval-all` targets.
- `test/evals/README.md` and `test/python/test_evals.py`: document and unit-test all new features.

## Design Review

### Code paths

```mermaid
flowchart LR
    CLI["main (test/evals/run_evals.py)"]:::changed --> Load["load_scenarios (test/evals/run_evals.py)"]:::changed
    CLI --> Run["run_scenario (test/evals/run_evals.py)"]:::changed
    Run --> Prep["prepare_workspace (test/evals/run_evals.py)"]:::changed
    Prep --> Installer["cli/sdlc-skills.js"]
    Prep --> Setup["setup_commands (shell)"]:::new
    Run --> Agent["agent CLI subprocess"]
    Run --> Eval["evaluate_assertions (test/evals/run_evals.py)"]:::changed
    Eval --> Linter["output_lint.py (skills/sdlc-config/scripts/output_lint.py)"]
    Run --> Out["write_outputs (test/evals/run_evals.py)"]

    classDef new fill:#d4edda,stroke:#28a745
    classDef changed fill:#fff3cd,stroke:#d39e00
```

```text
1. Run filtered scenarios (happy path): main [CHANGED] → load_scenarios [CHANGED] → run_scenario [CHANGED] → prepare_workspace [CHANGED] → cli/sdlc-skills.js → setup_commands [NEW] → agent CLI subprocess → evaluate_assertions [CHANGED] → write_outputs
2. Setup or install failure: prepare_workspace [CHANGED] → raises RuntimeError → run_scenario [CHANGED] → cleans workspace in finally → status ERROR
3. Assertion failure: evaluate_assertions [CHANGED] → returns passed=False entry → run_scenario [CHANGED] → status FAIL
```

### State machines

N/A — no state machine is added or changed.

### Interfaces and implementations

| Interface | Where | Status | Implementations | Callers |
| :--- | :--- | :--- | :--- | :--- |
| `Scenario` | `test/evals/run_evals.py:42` | Changed | `Scenario` dataclass (changed) | `load_scenarios`, `run_scenario`, `test/python/test_evals.py` |
| `load_scenarios` | `test/evals/run_evals.py:66` | Changed | `load_scenarios` function (changed) | `main`, `test/python/test_evals.py` |
| `prepare_workspace` | `test/evals/run_evals.py:137` | Changed | `prepare_workspace` function (changed) | `run_scenario`, `test/python/test_evals.py` |
| `evaluate_assertions` | `test/evals/run_evals.py:162` | Changed | `evaluate_assertions` function (changed) | `run_scenario`, `test/python/test_evals.py` |

All four changes add optional keyword arguments with backward-compatible defaults, so existing callers keep working unchanged.

#### `Scenario` (changed)
```diff
 @dataclass(frozen=True)
 class Scenario:
     id: str
     description: str
     fixture: str
     prompt: str
     timeout_seconds: int
     assertions: list[dict[str, object]]
+    skill: str | None = None
+    tags: tuple[str, ...] = ()
+    setup_commands: tuple[str, ...] = ()
```

#### `load_scenarios` (changed)
```diff
 def load_scenarios(
     scenarios_dir: str = SCENARIOS_DIR,
     selected_ids: list[str] | None = None,
+    skill_filter: str | None = None,
+    tag_filter: str | None = None,
 ) -> list[Scenario]:
```

#### `prepare_workspace` (changed)
```diff
-def prepare_workspace(fixture_path: str) -> str:
+def prepare_workspace(
+    fixture_path: str,
+    repo_root: str = REPO_ROOT,
+    agents: str | None = None,
+    setup_commands: tuple[str, ...] = (),
+) -> str:
```

#### `evaluate_assertions` (changed)
```diff
 def evaluate_assertions(
     assertions: list[dict[str, object]],
     workspace: str,
     stdout: str,
     repo_root: str,
+    baseline_head: str | None = None,
+    baseline_tags: tuple[str, ...] | None = None,
 ) -> list[dict[str, object]]:
```

### SOLID and patterns

| Rule | Result | Evidence |
| :--- | :--- | :--- |
| S | Holds | `prepare_workspace` owns workspace setup, `evaluate_assertions` owns deterministic checks, `run_scenario` orchestrates lifecycle and cleanup |
| O | Violation (justified) | `evaluate_assertions` dispatches assertion types with an `if/elif` chain; see Decisions (Assertion dispatch) |
| L | N/A — no inheritance hierarchy or interface substitution | — |
| I | Holds | Callers pass only the baseline git fields they need; optional defaults keep simple call sites minimal |
| D | Holds | `run_scenario` accepts `repo_root`, `fixtures_root`, and `cmd_template` as parameters for offline stub testing |

**Patterns:** None.

### Reuse

| New structure | Existing candidates (how you searched) | Decision | Reason |
| :--- | :--- | :--- | :--- |
| Skill installation in `prepare_workspace` | `setup_sandbox.py` `create_sandbox` (read `test/evals/setup_sandbox.py`) | Reuse | Calls the same `node cli/sdlc-skills.js install --agent <agents> --project` command while adding `.git/info/exclude` for clean eval trees |
| `dummy-app-openspec` fixture | `test/evals/fixtures/dummy-app` (listed `test/evals/fixtures/`) | Extend | Copies `dummy-app` and adds OpenSpec config, one living spec, and `paired_files` so existing `dummy-app` stays unchanged |

### Blast radius

| Area | Dependents | Tests | Risk | Mitigation |
| :--- | :--- | :--- | :--- | :--- |
| `Scenario` JSON schema | `test/evals/scenarios/*.json`, `test/check_skills.py` | `test/python/test_evals.py`, `test/python/test_check_skills.py` | Low | New fields (`skill`, `tags`, `setup_commands`) are optional with defaults; existing scenarios keep working |
| `prepare_workspace` skill installation | `run_scenario` (`test/evals/run_evals.py:258`), `test/python/test_evals.py` | `test/python/test_evals.py` | Medium | Task 2.2: unit-test skill install and `git status --porcelain == ""` via `.git/info/exclude` |
| Removing `ticket-kickoff-report-lint.json` | `test/python/test_evals.py:61` (`test_load_committed_smoke_scenarios`) | `test/python/test_evals.py` | Medium | Task 2.2: update `test_load_committed_smoke_scenarios` to assert reworked `config-gate-missing` and filter behavior |

**Outside this repository:** None (internal test harness only).

## Decisions

- **Ticket decision 1 (Epic 2 — Harness & skill installation):** `prepare_workspace()` auto-installs this branch's `skills/` via `cli/sdlc-skills.js` (excluded via `.git/info/exclude`) and runs single-turn scenarios on staged fixtures.
- **Ticket decision 2 (Epic 3 — Assertion & fixture design):** Use deterministic assertions only (9 new negative, file-content, and git checks) with offline staged fixture `dummy-app-openspec`; no LLM-as-a-judge.
- **Ticket decision 3 (Epic 6 — Contracts & sync):** Extend scenario JSON schema additively (`skill`, `tags`, `setup_commands`) and keep `test/evals/README.md` and `test/python/test_evals.py` in sync.
- **Ticket decision 4 (Epic 7 — Failure modes):** Rework `config-gate-missing.json` with a natural prompt and remove `ticket-kickoff-report-lint.json`; keep timeouts and `finally` cleanup.
- **Ticket decision 5 (Epic 8 — Rollout & compatibility):** Keep new work separate from `sk-48-skill-eval-harness`; add `--skill` and `--tag` filters plus `Makefile` targets (`eval-smoke`, `eval-all`).
- **Assertion dispatch (SOLID O justified):** Keep the `if/elif` chain in `evaluate_assertions` for the 14 deterministic assertion types rather than introducing a plugin registry. A registry adds indirection for a small, closed stdlib script; revisit only if assertion count grows past 25.

## Risks / Trade-offs

- **`.eval-prompt.txt` commit vs `git_no_new_commits`** → Record `baseline_head` and `baseline_tags` **after** `setup_commands` and the `.eval-prompt.txt` commit (or exclude `.eval-prompt.txt` via `.git/info/exclude` instead of committing it) so `git_no_new_commits` and `git_commit_matches` see the exact pre-agent `HEAD`. Excluding `.eval-prompt.txt` in `.git/info/exclude` is cleaner because `HEAD` stays on the fixture/setup commit.
- **`setup_commands` security** → `setup_commands` only runs commands from committed repo scenario files inside the isolated temp workspace.

## Open Questions

None.
