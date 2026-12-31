# Design: SK-105 Unified State-Aware Session Close-Out

## Context

Builds on SK-103 and SK-104 (`integration-pr.md`, `integration-direct.md`, `sdlc-ticket-kickoff`, `sdlc-pr-review`). Currently close-out is split across `sdlc-manual-test` (`stack_stop.py`), `sdlc-ticket-kickoff` Phase 6 (publish/direct land), and `sdlc-pr-review` (`"close it"`). Neither `.agents/research/` cleanup nor parent epic auto-close runs on single-ticket landing.

## Decisions

- **Ticket decision 1:** Define a single **Session close-out** section in both `integration-pr.md` and `integration-direct.md` covering (1) `stack_stop.py` teardown (respecting `foreign_work`), (2) deleting `{{research.dir}}`, (3) state-aware publish vs land, and (4) parent epic auto-close when zero open subtasks remain.
- **Ticket decision 2:** Delete the entire `{{research.dir}}` (default `.agents/research/`) folder on every session close-out, and note this lifecycle in `skills/sdlc-config/references/research-gate.md`.
- **Ticket decision 3:** Keep `foreign_work` critical stop intact for any process not started by this checkout.
- **Agent (auto) — trigger uniqueness:** `test/check_skills.py` forbids duplicate `triggers` across skills. Put `"close the session"`, `"the work is finished"`, and `"cierra la sesión"` in `sdlc-ticket-kickoff` frontmatter `triggers` (and keep `"close it"` / `"cierrala"` / `"mergeala"` in `sdlc-pr-review`), while both skills' prose instructions recognize all close-out synonyms in-session.

## Layer Changes

- **SKILL:** `skills/sdlc-config/references/integration-pr.md`, `skills/sdlc-config/references/integration-direct.md`, `skills/sdlc-config/references/research-gate.md`, `skills/sdlc-ticket-kickoff/SKILL.md`, `skills/sdlc-ticket-kickoff/references/implement-and-close.md`, `skills/sdlc-pr-review/SKILL.md`, `skills/sdlc-pr-review/references/review-report.md`.
- **DOCS:** `openspec/specs/session-closeout/spec.md` (via archive).

## Design Review

### Code paths

```mermaid
flowchart LR
    U["User says close the session / close it / work is finished"] --> CO["Session close-out [NEW] (integration-pr.md, integration-direct.md)"]
    CO --> STOP["stack_stop.py (skills/sdlc-manual-test/scripts/stack_stop.py)"]
    STOP -->|foreign process| FW["STOP critical: foreign_work"]
    STOP -->|stopped or none| RM["Delete research.dir [NEW] (.agents/research/)"]
    RM --> ROUTE{"Mode & PR state [NEW]"}
    ROUTE -->|pr + no PR| PUB["Push + pr-create + stage review (integration-pr.md)"]
    ROUTE -->|pr + approved PR OR direct| LAND["Archive + merge/squash + close-done [CHANGED]"]
    LAND --> EPIC["Check parent epic children [NEW]"]
    EPIC -->|0 open subtasks| CE["close-done parent epic [NEW]"]

    classDef new fill:#d4edda,stroke:#28a745
    classDef changed fill:#fff3cd,stroke:#ffc107
    class CO,RM,ROUTE,EPIC,CE new
    class LAND changed
```

```text
1. Close-out with no PR yet (pr mode): User -> Session close-out [NEW] -> stack_stop.py -> Delete research.dir [NEW] -> Push + pr-create + stage review
2. Close-out with approved PR or direct mode: User -> Session close-out [NEW] -> stack_stop.py -> Delete research.dir [NEW] -> Archive + merge/squash + close-done [CHANGED] -> Check parent epic children [NEW] -> close-done parent epic [NEW] (if 0 open)
3. Foreign process detected: stack_stop.py -> STOP critical: foreign_work
```

### State machines

| State machine | Where | Status | States added / removed | Transitions added / removed / changed | Who reads it |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Session close-out | `skills/sdlc-config/references/integration-pr.md` & `integration-direct.md` | New | + `Teardown`, `ResearchCleaned`, `Published`, `Landed`, `EpicClosed` | `Teardown -> ResearchCleaned -> Published (pr, no PR) / Landed (pr approved or direct) -> EpicClosed (0 open children)` | `sdlc-ticket-kickoff`, `sdlc-pr-review` |

```mermaid
stateDiagram-v2
    [*] --> Teardown: user says close the session / close it
    Teardown --> ResearchCleaned: stack_stop.py done (or none running)
    ResearchCleaned --> Published: pr mode, no PR yet (stage=review)
    ResearchCleaned --> Landed: pr mode with approved PR, or direct mode (close-done)
    Landed --> EpicClosed: parent epic has 0 open subtasks
    Published --> [*]
    Landed --> [*]
    EpicClosed --> [*]
```

### Interfaces and implementations

| Interface | Where | Status | Implementations | Callers |
| :--- | :--- | :--- | :--- | :--- |
| `Session close-out procedure` | `skills/sdlc-config/references/integration-pr.md` & `integration-direct.md` | New | `integration-pr.md`, `integration-direct.md` | `sdlc-ticket-kickoff` Phase 6, `sdlc-pr-review` close-out |

#### `Session close-out procedure` (new)
```markdown
## Session close-out ("close the session", "close it", "the work is finished")
1. Tear down checkout-owned test stack via `../sdlc-manual-test/scripts/stack_stop.py` (keep `foreign_work` stop).
2. Remove `{{research.dir}}` (default `.agents/research/`) if present.
3. State-aware publish or land (PR mode: no PR -> Publish; approved PR -> Land; direct mode -> Land).
4. On land, check parent epic (`parent` / `Part of`); if 0 open subtasks remain, run `close-done` on epic.
```

### SOLID and patterns

| Rule | Result | Evidence |
| :--- | :--- | :--- |
| S | Holds | Integration references own close-out steps; kickoff and pr-review delegate to them |
| O | Holds | Both `pr` and `direct` modes implement the same 4-step close-out contract independently |
| L | N/A — Markdown skill instructions | — |
| I | Holds | Skills load only their active mode's integration file (`integration-pr.md` or `integration-direct.md`) |
| D | Holds | Kickoff and pr-review depend on the shared integration close-out contract, not host-specific commands |

**Patterns:** None.

### Reuse

| New structure | Existing candidates (how you searched) | Decision | Reason |
| :--- | :--- | :--- | :--- |
| Test stack teardown | `skills/sdlc-manual-test/scripts/stack_stop.py` (grep `stack_stop.py`) | Reuse | Existing script already stops checkout-owned stacks and enforces `foreign_work` |
| Parent epic check | `tracker-github.md` `parent` and `children` operations (read file) | Reuse | Uses existing tracker contract operations without adding new adapter commands |

### Blast radius

| Area | Dependents | Tests | Risk | Mitigation |
| :--- | :--- | :--- | :--- | :--- |
| Skill `triggers` in `sdlc-ticket-kickoff` and `sdlc-pr-review` | `test/check_skills.py` (unique trigger check across all skills) | `test/check_skills.py` | Medium | Task 2.1: keep frontmatter trigger lists disjoint and verify `check_skills.py` passes |
| `research-gate.md` | `sdlc-ticket-kickoff`, `sdlc-ticket-audit`, `sdlc-epic-delivery` | `output_lint.py --kind artifact --template` | Low | Add concise note on `{{research.dir}}` cleanup without changing freshness rules |

**Outside this repository:** Downstream repositories running session close-out will have `.agents/research/` removed when closing a session, matching confirmed Decision 7.
