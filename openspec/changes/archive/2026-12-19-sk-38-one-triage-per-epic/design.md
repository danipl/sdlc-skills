# Design

## Context

Builds on SK-36 (the PR body format and `--kind pr`) and SK-37 (one worker per subtask). Both land
on their branches before this change is applied; this design describes the code after them. Today
Phase 4 step 5 in `pr` mode archives the change, pushes the subtask branch, creates a PR to the
default branch, waits for checks, and merges it. `sdlc-pr-triage` Step 1 takes the PR the user named
or `pr-list <ID>`. The ticket stage table moves a subtask to `done` when it lands on the default
branch.

## Goals / Non-Goals

**Goals:** one epic branch, one epic PR, one triage, one human stop for the merge; resume across the
epic branch; `direct` unchanged.

**Non-Goals:** kickoff (already one triage per ticket); triage layers and verdict rules; stacked PRs
per subtask into the epic branch.

## Design Review

### Code paths

```mermaid
flowchart TD
  A["Phase 3 accept (skills/sdlc-epic-delivery/SKILL.md)"]:::changed --> B["Create epic branch (skills/sdlc-epic-delivery/SKILL.md)"]:::new
  B --> C["Worker applies subtask (skills/sdlc-epic-delivery/SKILL.md)"]
  C --> D["Automatic sdlc-pr-review of the branch (skills/sdlc-pr-review/SKILL.md)"]:::changed
  D --> E["Squash onto epic branch, push it (skills/sdlc-epic-delivery/SKILL.md)"]:::new
  E -->|"more subtasks"| C
  E -->|"last subtask"| F["Epic PR, body --kind pr (skills/sdlc-config/references/integration.md)"]:::new
  F --> G["sdlc-pr-triage once (skills/sdlc-pr-triage/SKILL.md)"]:::changed
  G -->|"HUMAN_REVIEW"| H["One human stop"]
  G -->|"AUTO_MERGE and auto_merge true"| I["Rebase merge, close tickets (integration.md)"]:::changed
  H --> I
  classDef new fill:#d4f7d4
  classDef changed fill:#fff3c4
```

```text
1. Epic in pr mode: accept [CHANGED] → epic branch [NEW] → per subtask: worker → review [CHANGED] → squash onto epic branch [NEW] → epic PR [NEW] → triage once [CHANGED] → merge [CHANGED]
2. Review finds a BLOCKER: review [CHANGED] → worker fixes on the subtask branch → review again (3 rounds, then stop)
3. Triage HUMAN_REVIEW: triage [CHANGED] → one stop → the user merges or says "close it"
4. Direct mode: unchanged; each subtask squashes onto the default branch
```

### State machines

| State machine | Where | Status | States added / removed | Transitions added / removed / changed | Who reads it |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Subtask ticket stage | `skills/sdlc-epic-delivery/SKILL.md` "Ticket stages" | Changed | none | `review → done` now happens when the epic PR merges, not when the subtask lands | Phase 0 resume, Phase 5 report |
| Epic run landing | `skills/sdlc-epic-delivery/SKILL.md` Phase 4 step 5 | Changed | + `On epic branch`, + `Epic PR open` | `Applying → On epic branch`, `On epic branch → Epic PR open` (last subtask), `Epic PR open → Done` (merge) | Phase 0 resume table |

```mermaid
stateDiagram-v2
  Applying --> OnEpicBranch: review and gate pass, squash onto epic branch
  OnEpicBranch --> EpicPROpen: last subtask landed
  EpicPROpen --> Done: epic PR merged
  note right of OnEpicBranch: new state
  note right of EpicPROpen: new state
```

### Interfaces and implementations

| Interface | Where | Status | Implementations | Callers |
| :--- | :--- | :--- | :--- | :--- |
| `sdlc-pr-triage Step 1` | `skills/sdlc-pr-triage/SKILL.md` Step 1 | Changed | Step 1 text (changed) | `sdlc-epic-delivery` Phase 4, the user |

#### `sdlc-pr-triage Step 1` (changed)
```diff
 1. **PR:** the PR the user named, or code host `pr-list <ID>`. No PR → stop: ...
+   For an epic delivered by `sdlc-epic-delivery` in `pr` mode, the target is the epic PR; its
+   subtasks have no PR of their own.
```

It stays compatible: a ticket PR is found as before.

### SOLID and patterns

| Rule | Result | Evidence |
| :--- | :--- | :--- |
| S | Holds | Subtask landing (squash onto the epic branch) and epic landing (PR, triage, merge) are separate steps |
| O | Holds | `direct` mode keeps its own steps; the epic branch is a new `pr` path, not edits inside `direct` |
| L | N/A — no new implementation of an existing interface | — |
| I | N/A — skill text, no interface with members | — |
| D | Holds | The skill names code host operations (`pr-create`, `pr-merge`), not `gh` commands |

**Patterns:** None

### Reuse

| New structure | Existing candidates (how you searched) | Decision | Reason |
| :--- | :--- | :--- | :--- |
| Squash onto the epic branch | `integration.md` mode `direct` "Land" step 2 (read the file) | Reuse | The same squash steps, with the epic branch in place of the default branch |
| Epic PR body | SK-36 default body in `integration.md` "Publish" (read the SK-36 change) | Reuse | One part per subtask under the same headings |
| Epic branch name | `{{repo.branch_pattern}}` (read `sdlc.yaml`) | Reuse | Type `epic`, id and slug of the epic |

### Blast radius

| Area | Dependents | Tests | Risk | Mitigation |
| :--- | :--- | :--- | :--- | :--- |
| Ticket stage table | Phase 0 resume, Phase 5 report | none (text) | Medium | Task 1.3 updates resume and the report with the new stage moment |
| `integration.md` "Land" | kickoff, `sdlc-pr-review` close-out, `wild-frontend-designer` close-out | none (text) | Low | Task 1.4 adds a separate "Epic PR" section; ticket PR steps do not change |
| `sdlc-pr-triage` Step 1 | CI triage on any PR (`skills/sdlc-pr-triage/references/triage-ci.md`) | `test/python/test_triage.py` | Low | Text only; scripts unchanged |

**Outside this repository:** Release Please reads the commits on the default branch; a rebase merge keeps one Conventional Commit per subtask.

## Decisions

- **D1. Epic PR merge method: rebase, with `{{repo.merge_method}}` as fallback** (you chose it in
  Phase 2: one commit per subtask). It answers the ticket's open question.
- **D2. Ready or draft is asked once, for the epic PR.** A draft epic PR stays open at the end of the
  run; no wave waits for it, because subtasks land on the epic branch, not on the default branch. (auto)
- **D3. Subtask branches are not pushed** in `pr` mode; only the epic branch is pushed after each
  landing, so a stopped run can resume from the remote. (auto)
- **D4. The automatic subtask review runs `sdlc-pr-review` in branch mode** (no PR). A BLOCKER is
  fixed by the worker, up to 3 rounds, then the run stops. (auto)
- **D5. Closes lines**: the epic PR body has one `{{repo.closes_pattern}}` line per subtask and one
  for the epic, so the merge closes all of them. (auto)

## Risks / Trade-offs

- [The default branch moves during the run] The epic branch falls behind. → Before the epic PR, merge
  the default branch into a local copy and run the gate there; push a merge only on a conflict, and
  then merge the PR with `{{repo.merge_method}}`, because a branch with a merge commit cannot be
  rebase-merged (changed after review).
- [Host forbids rebase merges] One squash commit for the epic. → D1 fallback, named in the report.
