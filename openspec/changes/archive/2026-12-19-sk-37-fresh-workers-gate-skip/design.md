# Design

## Context

Builds on SK-36 (same `skills/sdlc-epic-delivery/SKILL.md`; this change is applied after SK-36 lands
on its branch). Today Phase 3.2 runs a wave "here" unless it has two or more real subtasks, because
"a parallel session costs a cold start". Phase 4 step 3 uses workers only for parallel waves, and the
worker brief asks for no report. `step0.md` 0.7 runs every gate command every time.

## Goals / Non-Goals

**Goals:** one fresh worker per subtask when the harness offers workers; a short worker report; a
safe gate skip by tree SHA; the report counts both.

**Non-Goals:** parallel waves (they already use workers); who lands (still the main session); the
user's environment.

## Design Review

### Code paths

```mermaid
flowchart LR
  M["Phase 4 main session (skills/sdlc-epic-delivery/SKILL.md)"]:::changed --> W["Worker per subtask (skills/sdlc-epic-delivery/SKILL.md)"]:::new
  W --> G["Verification gate 0.7 (skills/sdlc-config/references/step0.md)"]:::changed
  G --> T["gate-passed.txt tree check (step0.md 0.7)"]:::new
  W -->|"worker report"| M
  M --> R["Phase 5 epic report (skills/sdlc-epic-delivery/SKILL.md)"]:::changed
  classDef new fill:#d4f7d4
  classDef changed fill:#fff3c4
```

```text
1. Subtask with workers: Phase 4 [CHANGED] → worker [NEW] → gate [CHANGED] → worker report [NEW] → main session lands it
2. Same tree again: gate [CHANGED] → tree SHA in gate-passed.txt [NEW] → skipped, one line written
3. No workers: Phase 4 [CHANGED] → main session applies the subtask → gate [CHANGED]
```

### State machines

N/A — no state machine is added or changed.

### Interfaces and implementations

| Interface | Where | Status | Implementations | Callers |
| :--- | :--- | :--- | :--- | :--- |
| `Worker report` | `skills/sdlc-epic-delivery/SKILL.md` Phase 4 step 3 | New | the worker brief (new) | Phase 4 step 5 landing, Phase 5 report |
| `$SCRATCH/gate-passed.txt` | `skills/sdlc-config/references/step0.md` 0.7 | New | the gate rule (new) | every skill that runs the gate |

#### `Worker report` (new)
```text
Worker report: <ID>
Branch: <ticket-branch>
Commits: <short-sha> <subject> (one line each)
Gate: PASS on tree <tree-sha> | FAIL: <command and last error line>
Deviations from design.md: <one line each, or None>
Open points: <one line each, or None>
```

#### `$SCRATCH/gate-passed.txt` (new)
```text
<tree-sha> <YYYY-MM-DD HH:MM>
```

### SOLID and patterns

| Rule | Result | Evidence |
| :--- | :--- | :--- |
| S | Holds | The worker implements; the main session lands; the gate file only records passed trees |
| O | Holds | The skip is a check before the gate; the gate commands do not change |
| L | N/A — no new implementation of an existing interface | — |
| I | Holds | The worker report holds only what landing and the report read |
| D | N/A — no infrastructure dependency | — |

**Patterns:** None

### Reuse

| New structure | Existing candidates (how you searched) | Decision | Reason |
| :--- | :--- | :--- | :--- |
| Worker report | worker brief in Phase 4 step 3 (read the file) | Extend | The brief exists; it gets the report format |
| `gate-passed.txt` | none (grep "tree" and "gate" in `skills/`) | New | — |

### Blast radius

| Area | Dependents | Tests | Risk | Mitigation |
| :--- | :--- | :--- | :--- | :--- |
| `step0.md` 0.7 gate rule | every skill that runs the gate: kickoff Phase 6, epic Phase 4, pr-review, pr-feedback, wild-frontend | none (text) | Medium | Task 1.1 limits the skip to a clean worktree and an exact tree SHA, so a changed tree always runs |
| Epic Phase 4 | the landing step that reads the worker report | none (text) | Low | Task 1.2 lists the report fields that landing reads |

**Outside this repository:** None.

## Decisions

- **D1. Skip only on a clean worktree.** The tree SHA covers committed files only; uncommitted
  changes would not be checked. (auto)
- **D2. The record lives in `$SCRATCH`.** It is per session, never committed, and gone after a
  reboot, which only means one more gate run. (auto)
- **D3. The worker runs the gate, and the main session skips it when the tree did not change** (for
  example a landing without a rebase). (auto)

## Risks / Trade-offs

- [A worker's tree record is in its own scratchpad] The main session cannot read it. → The worker
  report gives the tree SHA; the main session writes it to its own `gate-passed.txt` only when it
  equals `git rev-parse <ticket-branch>^{tree}` (added after review).
