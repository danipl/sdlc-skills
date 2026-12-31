# Design: SK-104 Pre-Implementation Model-Switch Stop and Full OpenSpec Skill Routing

## Context

Builds on SK-103 (`skills/sdlc-config/references/integration-pr.md` and `skills/sdlc-epic-delivery/references/waves-and-reports.md`). Currently `autonomy.md` section 2 lets auto mode pass `plan.approve`, and several skills invoke raw `openspec` CLI steps instead of routing through the companion OpenSpec skills (`openspec-explore`, `openspec-propose`, `openspec-apply-change`, `openspec-verify-change`, `openspec-archive-change`) when installed.

## Decisions

- **Ticket decision 1:** Keep `plan.approve` as a gate ID in `autonomy.md` section 2 with `— always asks: planning always stops after propose / before apply-change (model-switch checkpoint)` (same pattern as `env.stop` and `config.write`, preserving `test/check_skills.py` gate-id validation), and add `plan.approve` to section 4 ("What auto mode never skips").
- **Ticket decision 2:** Add a clear model-switch warning right above the approval options in `kickoff-report.md` and `waves-and-reports.md`, and remove auto-pass wording for `plan.approve` in `sdlc-ticket-kickoff/SKILL.md`, `kickoff-report.md`, `sdlc-epic-delivery/SKILL.md`, and `waves-and-reports.md`.
- **Ticket decision 3:** Document all 5 companion skills (`openspec-explore`, `openspec-propose`, `openspec-apply-change`, `openspec-verify-change`, `openspec-archive-change`) and their CLI fallbacks in `skills/sdlc-config/references/openspec.md`, and reference them in `sdlc-grill`, `sdlc-ticket-kickoff`, `sdlc-epic-delivery`, `sdlc-pr-review`, `integration-pr.md`, and `integration-direct.md`.
- **Agent (auto) — no `AGENTS.md` edit needed:** `AGENTS.md` already states that auto mode passes the routine gates listed in `autonomy.md` section 2; updating `plan.approve` to `— always asks` in `autonomy.md` keeps `AGENTS.md` accurate without triggering a rules file edit.

## Layer Changes

- **SKILL:** `skills/sdlc-config/references/autonomy.md`, `skills/sdlc-config/references/openspec.md`, `skills/sdlc-config/references/integration-pr.md`, `skills/sdlc-config/references/integration-direct.md`, `skills/sdlc-ticket-kickoff/SKILL.md`, `skills/sdlc-ticket-kickoff/references/analyze-and-plan.md`, `skills/sdlc-ticket-kickoff/references/kickoff-report.md`, `skills/sdlc-ticket-kickoff/references/implement-and-close.md`, `skills/sdlc-epic-delivery/SKILL.md`, `skills/sdlc-epic-delivery/references/waves-and-reports.md`, `skills/sdlc-grill/SKILL.md`, `skills/sdlc-pr-review/SKILL.md`.
- **DOCS:** `openspec/specs/autonomy/spec.md` and `openspec/specs/openspec-routing/spec.md` (via archive).

## Design Review

### Code paths

```mermaid
flowchart LR
    PRO["openspec-propose / CLI [CHANGED] (analyze-and-plan.md, waves-and-reports.md)"] --> STOP["plan.approve STOP + Model-Switch Warning [CHANGED] (kickoff-report.md, waves-and-reports.md)"]
    STOP -->|user Proceed / Accept| APP["openspec-apply-change / CLI [CHANGED] (implement-and-close.md, waves-and-reports.md)"]
    APP --> VER["openspec-verify-change / CLI [NEW] (implement-and-close.md, waves-and-reports.md, sdlc-pr-review/SKILL.md)"]
    VER --> ARC["openspec-archive-change / CLI [CHANGED] (integration-pr.md, integration-direct.md, waves-and-reports.md)"]
    STOP -->|user switches model or refines| PRO

    classDef new fill:#d4edda,stroke:#28a745
    classDef changed fill:#fff3cd,stroke:#ffc107
    class VER new
    class PRO,STOP,APP,ARC changed
```

```text
1. Plan and stop (manual and auto mode): openspec-propose / CLI [CHANGED] -> plan.approve STOP + Model-Switch Warning [CHANGED] -> wait for user Proceed / Accept
2. Implement and verify: user Proceed / Accept -> openspec-apply-change / CLI [CHANGED] -> openspec-verify-change / CLI [NEW]
3. Archive on land: openspec-verify-change / CLI [NEW] -> openspec-archive-change / CLI [CHANGED]
```

### State machines

| State machine | Where | Status | States added / removed | Transitions added / removed / changed | Who reads it |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `plan.approve` gate in auto mode | `skills/sdlc-config/references/autonomy.md:45` | Changed | none | Removed auto-pass transition (`Proposed -> Implementing` without user); always transitions `Proposed -> Waiting for Proceed/Accept` | `sdlc-ticket-kickoff`, `sdlc-epic-delivery`, `test/check_skills.py` |

```mermaid
stateDiagram-v2
    [*] --> Proposed: openspec-propose
    Proposed --> AwaitingApproval: emit report + model-switch warning (manual and auto)
    note right of AwaitingApproval: Never auto-passed (SK-104)
    AwaitingApproval --> Implementing: user replies Proceed / Accept
    AwaitingApproval --> Proposed: user replies Refine / Suggest changes
```

### Interfaces and implementations

| Interface | Where | Status | Implementations | Callers |
| :--- | :--- | :--- | :--- | :--- |
| `plan.approve` | `skills/sdlc-config/references/autonomy.md:45` | Changed | `sdlc-ticket-kickoff`, `sdlc-epic-delivery` | `test/check_skills.py`, `openspec/specs/autonomy/spec.md` |
| `Companion OpenSpec skill routing` | `skills/sdlc-config/references/openspec.md:57` | Changed | `sdlc-grill`, `sdlc-ticket-kickoff`, `sdlc-epic-delivery`, `sdlc-pr-review`, `integration-pr.md`, `integration-direct.md` | All OpenSpec-enabled workflows |

#### `plan.approve` (changed)
```diff
-| `plan.approve` | `sdlc-ticket-kickoff` Phase 5 (Proceed); `sdlc-epic-delivery` Phase 3 (accept) | proceed when validation passed and no Open Question is critical |
+| `plan.approve` | `sdlc-ticket-kickoff` Phase 5 (Proceed); `sdlc-epic-delivery` Phase 3 (accept) | — always asks: planning always stops after `propose` / before `apply-change` so the user can review and switch models |
```

#### `Companion OpenSpec skill routing` (changed)
```diff
-`openspec init` installs `openspec-*` skills and `/opsx:*` commands in a project
-(`openspec-explore`, `openspec-propose`, `openspec-apply-change`, `openspec-update-change`,
-`openspec-sync-specs`, `openspec-archive-change`).
+`openspec init` installs `openspec-*` skills and `/opsx:*` commands in a project
+(`openspec-explore`, `openspec-propose`, `openspec-apply-change`, `openspec-verify-change`,
+`openspec-update-change`, `openspec-sync-specs`, `openspec-archive-change`).
```

### SOLID and patterns

| Rule | Result | Evidence |
| :--- | :--- | :--- |
| S | Holds | `autonomy.md` owns gate rules; `openspec.md` owns companion skill routing and CLI fallbacks |
| O | Holds | Adding `openspec-verify-change` extends the routing table in `openspec.md` without changing CLI fallback structure |
| L | N/A — Markdown skill instructions | — |
| I | Holds | Each skill references only the OpenSpec companion skill(s) for the stages it owns |
| D | Holds | Skills depend on the `openspec.md` contract rather than hardcoding CLI internals |

**Patterns:** None.

### Reuse

| New structure | Existing candidates (how you searched) | Decision | Reason |
| :--- | :--- | :--- | :--- |
| `plan.approve` never-skip rule | `config.write` / `env.stop` in `skills/sdlc-config/references/autonomy.md:53-54` (read file) | Reuse | Uses the same `— always asks` table syntax and section 4 list |
| `openspec-verify-change` routing | `Companion OpenSpec skills` in `skills/sdlc-config/references/openspec.md:57` (read file) | Extend | Adds `Verify` row alongside existing `Propose`/`Apply`/`Update`/`Archive` |

### Blast radius

| Area | Dependents | Tests | Risk | Mitigation |
| :--- | :--- | :--- | :--- | :--- |
| `autonomy.md` `plan.approve` row | `test/check_skills.py:429` (`check_gate_ids`, `check_autonomy_rules`), `sdlc-ticket-kickoff/SKILL.md`, `sdlc-epic-delivery/SKILL.md` | `test/check_skills.py`, `test/python/test_check_skills.py` | Medium | Task 2.1: keep `plan.approve` in section 2 table and verify `check_skills.py` + unit tests pass |
| `SKILL.md` line limits | `sdlc-ticket-kickoff/SKILL.md` (80 lines), `sdlc-epic-delivery/SKILL.md` (61 lines), `sdlc-pr-review/SKILL.md` (53 lines), `sdlc-grill/SKILL.md` (51 lines) | `test/check_skills.py` (`<= 200` lines) | Low | Keep edits terse so all `SKILL.md` files stay well under 200 lines |

**Outside this repository:** Downstream users running `sdlc-ticket-kickoff` or `sdlc-epic-delivery` in auto mode will now pause once at `plan.approve` before implementation starts, matching the confirmed grill decision.
