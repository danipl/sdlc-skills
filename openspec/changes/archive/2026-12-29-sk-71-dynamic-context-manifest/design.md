# Design

## Context

`skills/sdlc-config/scripts/sdlc_config.py` is the stdlib-only config reader run at Step 0 by every skill via `sdlc_config.py ready --skill <name>`. Today it checks readiness and prints `OK` / `RESULT READY`, while `skills/sdlc-config/references/step0.md` instructs every skill to load 8 shared references unconditionally. Splitting `integration.md` by mode and emitting a tailored `LOAD:` manifest from `sdlc_config.py ready` cuts startup token usage immediately and establishes the routing contract for SK-72 through SK-75.

## Goals / Non-Goals

**Goals:**
- Emit deterministic, skill- and config-specific `LOAD: <config>/references/<file>` lines from `sdlc_config.py ready --skill <name>` when the config is ready.
- Split `integration.md` into `integration-pr.md` and `integration-direct.md` while keeping a thin `integration.md` pointer so unmigrated links remain valid.
- Compress `step0.md` to instruct loading only the files listed by `sdlc_config.py ready --skill <name>`.
- Document the agent-first skill authoring rule in `AGENTS.md`.
- Add `MAX_SKILL_LINES = 200` with a temporary `SKILL_LINES_BASELINE` ratchet, `TARGET_DESCRIPTION = 500` warning, and skill byte/token totals in `test/check_skills.py`.

**Non-Goals:**
- Rewriting individual `SKILL.md` files (SK-72 through SK-75).
- Changing `.agents/sdlc.yaml` schema, `output_lint.py` rules, or `cli/sdlc-skills.js`.

## Layer-by-Layer Changes

### 1. SCRIPT (`skills/sdlc-config/scripts/`)
- `skills/sdlc-config/scripts/sdlc_config.py`:
  - Add `SKILL_CONTEXT` capability map (which skills use tracker, code host, OpenSpec, autonomy table, integration landing, output standard).
  - Add `context_manifest(cfg, skill)` returning ordered `<config>/references/<file>` paths for the skill and config.
  - In `main()` under `ready`, when `not problems`, print `LOAD: <path>` lines before `RESULT READY`.

### 2. SKILL (`skills/sdlc-config/references/`)
- Split `skills/sdlc-config/references/integration.md` into:
  - `skills/sdlc-config/references/integration-pr.md`: shared commit titles + Mode `pr` (ready/draft, PR body, publish, land, choice).
  - `skills/sdlc-config/references/integration-direct.md`: shared commit titles + Mode `direct` (land, choice).
  - `skills/sdlc-config/references/integration.md`: thin pointer to `integration-pr.md` and `integration-direct.md` so unmigrated links stay valid.
- Compress `skills/sdlc-config/references/step0.md`: keep the configuration gate (`sdlc_config.py ready --skill <name>`), `NOT_READY` handoff template, manifest-driven loading (`LOAD:` lines), project rules (`AGENTS.md`), verification gate order, and auto-mode status line.

### 3. DOCS (`AGENTS.md`)
- Add a contributor rule in `AGENTS.md`: keep `SKILL.md` as a terse agent-first router (`<=200` lines, description `<=500` chars target, no Mermaid diagrams in `SKILL.md`), placing phase details and report templates in `references/`.

### 4. TEST (`test/`)
- `test/check_skills.py`:
  - Lower `MAX_SKILL_LINES` from `500` to `200` and add `SKILL_LINES_BASELINE` with current line counts for skills over 200 lines so skills can only shrink.
  - Add `TARGET_DESCRIPTION = 500` warning for descriptions between 501 and 1,024 chars.
  - Add `print_size_stats(names)` printing total `SKILL.md` bytes and estimated tokens (`bytes // 4`).
- `test/python/test_sdlc_config.py` and `test/python/test_check_skills.py`:
  - Add unit tests for `context_manifest()` and `ready --skill` output across skills and configs (`tracker.type: none`, `openspec.enabled: false`, `repo.integration: direct` vs `pr`, `autonomy.auto_mode: true` vs `false`).
  - Add unit tests for `SKILL_LINES_BASELINE` ratchet (fail on growth, warn when under 200 while still in baseline, pass when under 200 and removed) and `TARGET_DESCRIPTION` warning.

### Invariants Check
- **Invariant 1 (Project-agnostic):** `context_manifest()` reads all flags from `.agents/sdlc.yaml`; no project values in skills or scripts.
- **Invariant 2 (Approval gates):** Every gate and critical category stays intact; `autonomy.md` and `step0.md` handoff gate are preserved.
- **Invariant 3 (Step 0):** `step0.md` remains mandatory and starts with `sdlc_config.py ready --skill <name>`.

## Design Review

### Code paths

```mermaid
flowchart LR
  S["Skill Step 0 (skills/sdlc-config/references/step0.md)"]:::changed --> R["sdlc_config.main ready (skills/sdlc-config/scripts/sdlc_config.py)"]:::changed
  R --> RD["readiness (skills/sdlc-config/scripts/sdlc_config.py)"]
  RD -->|problems| NR["Print NOT_READY + RESULT NOT_READY"]
  RD -->|no problems| CM["context_manifest (skills/sdlc-config/scripts/sdlc_config.py)"]:::new
  CM --> PR["LOAD integration-pr.md (skills/sdlc-config/references/integration-pr.md)"]:::new
  CM --> DR["LOAD integration-direct.md (skills/sdlc-config/references/integration-direct.md)"]:::new
  CM --> OK["Print OK + LOAD lines + RESULT READY"]:::changed
  CS["check_skill (test/check_skills.py)"]:::changed --> ST["print_size_stats (test/check_skills.py)"]:::new
  classDef new fill:#d4edda,stroke:#28a745
  classDef changed fill:#fff3cd,stroke:#d39e00
```

```text
1. Ready path: Skill Step 0 [CHANGED] -> sdlc_config.main ready [CHANGED] -> readiness -> context_manifest [NEW] -> prints OK, LOAD lines (integration-pr.md [NEW] or integration-direct.md [NEW]), and RESULT READY
2. Not-ready path: Skill Step 0 [CHANGED] -> sdlc_config.main ready [CHANGED] -> readiness -> prints NOT_READY lines and RESULT NOT_READY (no LOAD lines)
3. Static gate path: check_skill [CHANGED] -> enforces MAX_SKILL_LINES + SKILL_LINES_BASELINE + TARGET_DESCRIPTION -> print_size_stats [NEW]
```

### State machines

N/A — no state machine is added or changed.

### Interfaces and implementations

| Interface | Where | Status | Implementations | Callers |
| :--- | :--- | :--- | :--- | :--- |
| `context_manifest(cfg, skill)` | `skills/sdlc-config/scripts/sdlc_config.py` | New | `context_manifest` in `sdlc_config.py` | `sdlc_config.main`, `test/python/test_sdlc_config.py` |
| `sdlc_config.py ready --skill <name>` | `skills/sdlc-config/scripts/sdlc_config.py:217` | Changed | `main()` in `sdlc_config.py` | All 12 `SKILL.md` Step 0 gates, `test/python/test_sdlc_config.py` |

#### `context_manifest(cfg, skill)` (new)
```python
def context_manifest(cfg: dict, skill: str | None) -> list[str]:
    """Return ordered <config>/references/<file> paths required for skill and cfg."""
```

#### `sdlc_config.py ready --skill <name>` (changed)
```diff
  OK <path> (for <skill>)
+ LOAD: <config>/references/principles.md
+ LOAD: <config>/references/output-standard.md
+ ...
  RESULT READY
```

### SOLID and patterns

| Rule | Result | Evidence |
| :--- | :--- | :--- |
| S | Holds | `context_manifest` computes reference paths separately from `readiness` validation and CLI formatting in `main`. |
| O | Holds | Skill reference needs are declared in the `SKILL_CONTEXT` table; adding a skill adds one dict entry without editing branching logic. |
| L | N/A — no inheritance or interface substitution added | — |
| I | Holds | Callers that only check `RESULT READY` or `OK` are unaffected; `LOAD:` lines are additive. |
| D | Holds | `context_manifest` takes a plain `cfg` dict instead of reading disk directly, so tests inject configs without temp files. |

**Patterns:** Table-driven dispatch (`SKILL_CONTEXT` map in `sdlc_config.py` mirrors existing `SKILL_NEEDS`).

### Reuse

| New structure | Existing candidates (how you searched) | Decision | Reason |
| :--- | :--- | :--- | :--- |
| `SKILL_CONTEXT` + `context_manifest` | `SKILL_NEEDS` in `skills/sdlc-config/scripts/sdlc_config.py` (read file) | Extend | Follows the exact `SKILL_NEEDS` dict pattern in `sdlc_config.py` without changing `readiness()`. |
| `SKILL_LINES_BASELINE` | `DESCRIPTION_BASELINE` in `test/check_skills.py` (read file) | Extend | Mirrors the existing ratcheting baseline pattern in `test/check_skills.py`. |
| `integration-pr.md` / `integration-direct.md` | `skills/sdlc-config/references/integration.md` (read file) | Extend | Splits the existing file by mode while keeping `integration.md` as a pointer. |

### Blast radius

Not run — recommended: changed interface (`sdlc_config.py ready --skill <name>`) called by all skills and shared Step 0 reference (`step0.md`).

## Decisions

- **Ticket decision 1 (Epic 3 — Dynamic context routing):** Emit `LOAD:` lines from `sdlc_config.py ready --skill <name>` and split `integration.md` into `integration-pr.md` and `integration-direct.md`.
- **Ticket decision 2 (Epic 4 — Project invariants):** Preserve every approval gate, gate id, critical decision category, `Part:` line, Step 0 config gate, and project-agnosticism rule.
- **Ticket decision 3 (Epic 5 — Contracts and sync):** Add compact agent-first authoring rule to `AGENTS.md`, lower `MAX_SKILL_LINES` to `200` with `SKILL_LINES_BASELINE` ratchet and `500`-char target description warning in `test/check_skills.py`, and leave `output_lint.py` unchanged.
- **Keep `integration.md` as a thin pointer:** Unmigrated skills and references still link `integration.md` until SK-72 through SK-75 complete; keeping a short pointer preserves all links and passes `check_skills.py`.
- **Additive `LOAD:` output format:** Existing tests and scripts match `RESULT READY` and `OK <path>`; placing `LOAD:` lines between `OK` and `RESULT READY` keeps existing parsers compatible.

## Risks / Trade-offs

- **Existing tests checking `sdlc_config.py ready` stdout** -> verify `test/python/test_sdlc_config.py` asserts substring/line presence rather than exact whole-stdout equality, and update tests if needed.
- **Reference link breakage from splitting `integration.md`** -> keep `integration.md` as a pointer to `integration-pr.md` and `integration-direct.md`, verified by `test/check_skills.py`.

## Open Questions

None.
