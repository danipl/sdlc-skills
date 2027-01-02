# Design: [SK-107] Run sdlc-epic-delivery as an orchestrator with fresh child sessions per subtask

## Layer-by-Layer Plan

1. **SKILL (`skills/sdlc-epic-delivery/`, `skills/sdlc-config/`):**
   - `skills/sdlc-epic-delivery/SKILL.md`: state the orchestrator model in the overview and invariants (harness-detected child sessions for Phase 1 investigation and Phase 4 implementation; single-publisher orchestrator for everything else; concurrent drain-and-hold failure holdback; keep `SKILL.md` under 200 lines).
   - `skills/sdlc-epic-delivery/references/waves-and-reports.md`:
     - Update Phase 1 guidance (referenced from `SKILL.md`) with the read-only investigation child-session brief contract.
     - Update Phase 3 planning and proposal template to show dependency streams alongside waves (keeping `Wave` wording compatible with `test/evals/scenarios/epic-delivery-wave-proposal-stop.json`).
     - Update Phase 4 Step A to replace the rigid wave barrier loop with a dependency-stream (DAG) scheduler: parallel fresh child sessions in isolated worktrees when supported, serialized fresh child sessions when worktrees are unavailable, and single-session fallback when child sessions are unavailable.
     - Define the Phase 4 implementation child-session brief contract (accepted OpenSpec change, branch/worktree, propagated auto mode without re-asking, verify gate, local commit only, no push/PR/ticket close).
     - Define concurrent failure holdback (stop launching new subtasks, drain in-flight child sessions to local commits, hold all publishing) and `single_pr` unexpected merge conflict handling.
     - Update Phase 5 report `Ran` column values (`Child (parallel)` / `Child (serial)` / `Here`).
   - `skills/sdlc-config/SKILL.md` (`## Skill family`): update the `sdlc-epic-delivery` one-line description (paired with `README.md`).
2. **DOCS (`README.md`, `docs/skills/sdlc-epic-delivery.md`):**
   - `README.md` (`## Skills`): update the `sdlc-epic-delivery` one-line description to match `skills/sdlc-config/SKILL.md` (`rules.paired_files`).
   - `docs/skills/sdlc-epic-delivery.md`: document orchestrator mode, Phase 1 and Phase 4 child-session delegation, stream scheduling, fallbacks, and updated report templates.
3. **TEST (`test/evals/scenarios/`):**
   - Add `test/evals/scenarios/epic-delivery-orchestrator-streams.json` to verify that `sdlc-epic-delivery` identifies independent dependency streams and plans fresh child-session execution while stopping at `plan.approve` before editing application code.
   - Run `npm test`, `python3 -I test/check_skills.py`, `python3 -m unittest discover -s test/python`, and `output_lint.py`.

## Design Review

### Code paths

```mermaid
flowchart TD
    O0["Phase 0 Resume (skills/sdlc-epic-delivery/SKILL.md)"] --> P1{"Harness Child Sessions? (waves-and-reports.md)"}
    P1 -->|Yes| C1["Parallel Read-Only Investigation Child Sessions (waves-and-reports.md)"]
    P1 -->|No| S1["Main-Session Investigation (skills/sdlc-epic-delivery/SKILL.md)"]
    C1 --> SYN["Orchestrator Synthesis, Streams & Phase 2-3 (waves-and-reports.md)"]
    S1 --> SYN
    SYN -->|Accept| P4{"Worktree Isolation? (waves-and-reports.md)"}
    P4 -->|Child + Worktrees| PAR["Stream Scheduler: Parallel Fresh Child Sessions (waves-and-reports.md)"]
    P4 -->|Child, No Worktrees| SER["Serialized Fresh Child Sessions (waves-and-reports.md)"]
    P4 -->|No Child Sessions| FB["Single-Session Fallback (waves-and-reports.md)"]
    PAR --> INT["Orchestrator Integrate, Re-Verify, Archive & Publish (waves-and-reports.md)"]
    SER --> INT
    FB --> INT
    PAR -->|3-Round Fail / Critical| HOLD["Drain In-Flight Sessions & Hold Publishing (waves-and-reports.md)"]
    INT -->|Behavioral Conflict| HOLD
    INT --> P5["Phase 5 Epic Report (waves-and-reports.md)"]
    HOLD --> P5

    classDef new fill:#d4f4dd,stroke:#1b7f37
    classDef changed fill:#fff3cd,stroke:#9a6700
    class C1,SER,HOLD new
    class P1,SYN,P4,PAR,INT,P5 changed
```

```text
1. Orchestrator happy path (child sessions + worktrees): Phase 0 Resume -> Parallel Read-Only Investigation Child Sessions [NEW] -> Orchestrator Synthesis, Streams & Phase 2-3 [CHANGED] -> Stream Scheduler: Parallel Fresh Child Sessions [CHANGED] -> Orchestrator Integrate, Re-Verify, Archive & Publish [CHANGED] -> Phase 5 Epic Report [CHANGED]
2. Orchestrator serialized path (child sessions, no worktrees): Phase 0 Resume -> Parallel Read-Only Investigation Child Sessions [NEW] -> Orchestrator Synthesis, Streams & Phase 2-3 [CHANGED] -> Serialized Fresh Child Sessions [NEW] -> Orchestrator Integrate, Re-Verify, Archive & Publish [CHANGED] -> Phase 5 Epic Report [CHANGED]
3. Single-session fallback (no child sessions): Phase 0 Resume -> Main-Session Investigation -> Orchestrator Synthesis, Streams & Phase 2-3 [CHANGED] -> Single-Session Fallback -> Orchestrator Integrate, Re-Verify, Archive & Publish [CHANGED] -> Phase 5 Epic Report [CHANGED]
4. Concurrent failure or critical decision holdback: Stream Scheduler [CHANGED] -> Drain In-Flight Sessions & Hold Publishing [NEW] -> Phase 5 Epic Report [CHANGED]
5. Unexpected behavioral merge conflict in single_pr: Orchestrator Integrate [CHANGED] -> Drain In-Flight Sessions & Hold Publishing [NEW] -> Phase 5 Epic Report [CHANGED]
```

### State machines

| State machine | Where | Status | States added / removed | Transitions added / removed / changed | Who reads it |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Epic Phase 4 execution state | `skills/sdlc-epic-delivery/references/waves-and-reports.md:59` | Changed | + `Draining` (in-flight child sessions finishing after holdback trigger) | `Running -> Draining -> Held (BLOCKED/FAILED)`; per-stream `ParentVerified -> ChildDispatched` (replaces wave barrier) | `sdlc-epic-delivery` orchestrator, Phase 0 resume |

```mermaid
stateDiagram-v2
    [*] --> ReadyToSchedule : Proposal accepted
    ReadyToSchedule --> Running : Dispatch ready subtasks (stream/DAG)
    Running --> Running : Parent verified -> dispatch next in stream
    Running --> Draining : Failure (3 rounds) or critical decision
    note right of Draining : New state — no new subtasks launched; in-flight sessions commit locally
    Draining --> Held : All in-flight sessions settled
    Running --> Publishing : All streams verified locally
    Publishing --> Published : Archive + push/PRs complete
    Held --> [*]
    Published --> [*]
```

### Interfaces and implementations

| Interface | Where | Status | Implementations | Callers |
| :--- | :--- | :--- | :--- | :--- |
| `InvestigationChildBrief` | `skills/sdlc-epic-delivery/references/waves-and-reports.md` | New | Prompt contract in `waves-and-reports.md` | `sdlc-epic-delivery` Phase 1 orchestrator |
| `ImplementationChildBrief` | `skills/sdlc-epic-delivery/references/waves-and-reports.md` | Changed | Prompt contract in `waves-and-reports.md` | `sdlc-epic-delivery` Phase 4 orchestrator |

#### `InvestigationChildBrief` (new)

```markdown
Inputs: subtask ID + body, living specs list, project rules (.agents/sdlc.yaml).
Rules: read-only (no edits, no branches, no commits, no tracker changes).
Output: touched files, prior implementation/drift, explicit/implicit dependencies, invariants touched, open questions.
```

#### `ImplementationChildBrief` (changed)

```diff
- Brief: apply accepted change, run verification gate, commit on branch, do NOT push or open PRs.
+ Inputs: subtask ID, accepted openspec/changes/<change>/, target branch/worktree, propagated auto mode (do not re-ask).
+ Rules: apply accepted change, tick tasks.md, run openspec-verify-change + verification gate (max 3 fix rounds), commit locally; NEVER push, open PRs, merge to default_branch, or close tickets.
+ Return: commit SHA(s), gate results, or escalation report (3-round failure / unforeseen critical decision).
```

Both contracts are internal to `sdlc-epic-delivery` and backward-compatible with all existing `.agents/sdlc.yaml` configurations.

### SOLID and patterns

| Rule | Result | Evidence |
| :--- | :--- | :--- |
| S | Holds | Orchestrator owns coordination, synthesis, integration, and publishing; child sessions own isolated read-only investigation or single-subtask implementation. |
| O | Holds | Execution modes (parallel worktrees, serialized child sessions, single-session fallback) extend the scheduler without altering publishing topologies (`single_pr`, `stacked_prs`, `direct`). |
| L | N/A — Markdown skill instructions, no runtime class hierarchy | — |
| I | Holds | Investigation child brief requests only read-only analysis outputs; implementation child brief carries only subtask apply/verify/commit rules. |
| D | Holds | Skill depends on generic harness capabilities (child sessions, worktree isolation) rather than vendor-specific tool names. |

**Patterns:** Orchestrator-Worker (in `skills/sdlc-epic-delivery/references/waves-and-reports.md`) — isolates per-subtask context while keeping one publisher for git and tracker state.

### Reuse

| New structure | Existing candidates (how you searched) | Decision | Reason |
| :--- | :--- | :--- | :--- |
| `InvestigationChildBrief` | none (`grep -rn "subagent\|worktree\|child session" skills/`) | New | No existing read-only subtask investigation brief exists in `skills/`. |
| `ImplementationChildBrief` | `waves-and-reports.md:69` worktree brief (`grep -rn "worktree" skills/sdlc-epic-delivery/`) | Extend | Extends the existing worker brief to cover all subtasks, auto-mode propagation, and escalation returns. |
| `epic-delivery-orchestrator-streams.json` | `test/evals/scenarios/epic-delivery-wave-proposal-stop.json` (`ls test/evals/scenarios/`) | Extend | Follows the same `dummy-app-openspec` fixture and assertion schema. |

### Blast radius

Auto: `design.blast_radius` → run — touches `rules.paired_files` (`README.md` + `skills/sdlc-config/SKILL.md`) and `rules.invariants` (gates and harness-agnostic skill wording).

| Area | Dependents | Tests | Risk | Mitigation |
| :--- | :--- | :--- | :--- | :--- |
| `skills/sdlc-epic-delivery/SKILL.md` & `waves-and-reports.md` | `test/check_skills.py`, `test/evals/scenarios/epic-delivery-*.json`, `docs/skills/sdlc-epic-delivery.md` | `test/check_skills.py`, `npm test`, `epic-delivery-wave-proposal-stop.json` | Medium | Task 1.2 keeps `Wave` column/terminology compatible with existing eval regex `Wave\|wave` and keeps `SKILL.md` under 200 lines. |
| Paired skill catalog (`README.md` `## Skills`, `skills/sdlc-config/SKILL.md` `## Skill family`) | `test/check_skills.py` (`check_catalog`), `output_lint.py` | `test/check_skills.py`, `output_lint.py` | Low | Task 2.1 updates both sides together and runs `output_lint.py` + `check_skills.py`. |
| `skills/sdlc-epic-delivery/SKILL.md` gates (`research`, `decision`, `plan.approve`, `land`) | `test/check_skills.py` (`check_gate_ids`, `check_living_spec_guards`), `openspec/specs/autonomy/spec.md` | `test/check_skills.py`, `test/python` | Low | Task 1.1 preserves the exact `Part:` line, `plan.approve` stop with model-switch warning, and `output_lint.py --kind pr` guard. |

**Outside this repository:** Users running `npx` or Homebrew installs of `sdlc-skills` receive the updated skill on the next release; all existing `.agents/sdlc.yaml` files remain compatible with zero migration.

## Decisions

- **Ticket decision 1:** Orchestrator delegates Phase 1 investigation and Phase 4 implementation (one fresh child session per subtask, scheduled across independent subtasks and dependency streams) to child sessions, and owns all other phases.
- **Ticket decision 2:** Orchestrator owns `git push`, PR creation, and tracker stage transitions; child sessions only read in Phase 1 or edit, verify, and commit locally in Phase 4.
- **Ticket decision 3:** Multi-session orchestration is purely harness-detected at runtime with zero new `.agents/sdlc.yaml` keys (parallel worktrees, serialized child sessions without worktrees, or single-session fallback).
- **Ticket decision 4:** Skill wording stays harness-agnostic, preserves all approval gates, keeps `SKILL.md` at most 200 lines, and propagates auto mode to child sessions without re-asking.
- **Ticket decision 5:** Keep paired skill catalog files (`README.md` and `skills/sdlc-config/SKILL.md`) in sync if the summary changes, and update `docs/skills/sdlc-epic-delivery.md` and `epic-delivery` OpenSpec capability.
- **Ticket decision 6:** Concurrent failure holdback stops launching new subtasks, lets in-flight sessions commit locally, holds all publishing, and reports `BLOCKED` or `FAILED`; trivial non-behavioral `single_pr` merge conflicts are resolved and re-verified, while behavioral or persistent conflicts trigger holdback.
- **Ticket decision 7:** Existing `.agents/sdlc.yaml` files work unchanged and single-session harnesses fall back transparently.
- **Ticket decision 8:** Pass `npm test`, `python3 -I test/check_skills.py`, `python3 -m unittest discover -s test/python`, and `output_lint.py`, and add eval and OpenSpec scenarios.

## Risks and Trade-offs

- **Shared local test resources in parallel streams:** Running two test suites concurrently can fail if they bind the same local port or database. Mitigation: Phase 1 dependency synthesis flags shared-resource conflicts and serializes conflicting subtasks into the same stream.
- **Unarchived `sk-82-epic-delivery-at-once` change:** `openspec/specs/epic-delivery/spec.md` is not yet on `main`. Mitigation: `specs/epic-delivery/spec.md` uses `ADDED Requirements` with distinct requirement titles so both changes archive cleanly.

## Open Questions

None.
