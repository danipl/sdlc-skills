# Design: [SK-82] Deliver whole epic at once in sdlc-epic-delivery

## Context

See `proposal.md` for motivation and scope. Today `skills/sdlc-epic-delivery/SKILL.md` and
`skills/sdlc-epic-delivery/references/waves-and-reports.md` land each wave immediately after building
it, which blocks multi-wave epics whenever PRs are opened as draft or gated by `REVIEW_REQUIRED`,
and pushes partial epics in `direct` mode. All 11 requirements were confirmed in `sdlc-grill` on
2026-12-29 (ticket [SK-82](https://github.com/danipl/sdlc-skills/issues/82)).

## Goals / Non-Goals

**Goals:**
- Resolve every critical question, cross-subtask ambiguity, and `ready vs draft` choice in Phase 2
  before entering Phase 3 or Phase 4.
- Build and verify every wave locally before any remote publish (`pr` or `direct`).
- Support `repo.epic_delivery` (`single_pr` default, or `stacked_prs`) in `sdlc_config.py`,
  `code-host.md`, and `sdlc-epic-delivery`.
- Keep `skills/sdlc-epic-delivery/SKILL.md` at most 200 lines, preserve all 4 gates and its `Part:`
  line, and keep `output_lint.py --kind pr` and `--landing` checks intact.

**Non-Goals:**
- Auto-merging PRs or cascading rebases/retargets after Wave 1 merges in `stacked_prs`.
- A separate epic integration branch alongside subtask PRs.
- Changing single-ticket `sdlc-ticket-kickoff` or `integration-pr.md` single-ticket `Publish`.

## Layer-by-Layer Plan

1. **SKILL (`skills/`):**
   - `skills/sdlc-config/references/code-host.md`: extend `pr-create` to accept optional `<base>`
     (default `{{repo.default_branch}}`), mapping to `--base <base>` on GitHub and
     `--target-branch <base>` on GitLab.
   - `skills/sdlc-config/references/sdlc.template.yaml`: document optional
     `repo.epic_delivery: single_pr # single_pr | stacked_prs` under `repo:`.
   - `skills/sdlc-config/references/setup-and-doctor.md`: mention `repo.epic_delivery` in setup
     unknowns when `repo.integration` is `pr`.
   - `skills/sdlc-epic-delivery/SKILL.md` (keep `<= 200` lines, preserve `Part:` line and gates
     `research`, `decision`, `plan.approve`, `land`, and `output_lint.py --kind pr` / `--landing`):
     update invariants (upfront Phase 2 resolution including `ready vs draft`, build-all-before-publish,
     hold all publishing on failure, no auto-merge in `pr` mode), Phase 0 resume table (`single_pr`
     epic branch and `stacked_prs` chains, skip merged subtasks), and Phase 1–2 upfront clarification.
   - `skills/sdlc-epic-delivery/references/waves-and-reports.md`: update Phase 3 (branch strategy
     for `single_pr` vs `stacked_prs` with multi-parent linearization, epic proposal showing delivery
     topology and ready/draft choice), Phase 4 (build and verify all waves locally; archive OpenSpec
     changes before PR publish; publish all PRs at once without auto-merge and set subtasks + epic
     to `review`; `direct` mode squash all subtasks and push `default_branch` once; holdback on
     failure or host `--draft` refusal), and Phase 5 report template (reflecting `In Review` / open
     PRs in `pr` mode vs `Closed` in `direct` mode).
   - Paired files (`README.md` `## Skills` and `skills/sdlc-config/SKILL.md` `## Skill family`):
     update both sides together if the one-line summary of `sdlc-epic-delivery` changes (keep both
     in sync per `rules.paired_files`).
2. **SCRIPT (`skills/*/scripts/`):**
   - `skills/sdlc-config/scripts/sdlc_config.py`: add `"repo.epic_delivery": ("single_pr", "stacked_prs")`
     to `ENUMS`. No change needed in `readiness()` because it already validates every key in `ENUMS`
     only when present (`val is not None`), so omitting `repo.epic_delivery` stays valid.
3. **CLI (`cli/`, `packaging/`):** N/A — no installer or packaging changes.
4. **TEST (`test/`):**
   - `test/python/test_sdlc_config.py`: add tests verifying `repo.epic_delivery` accepts `single_pr`,
     `stacked_prs`, and omission, and rejects invalid values.
   - `test/evals/scenarios/`: add or update an eval scenario covering upfront `ready vs draft` /
     topology proposal and stop at `plan.approve`.
5. **INFRA (`.github/`):** N/A — existing CI already runs `npm test`, `test/check_skills.py`,
   `test/python`, `py_compile`, and `output_lint.py`.
6. **DOCS (`README.md`, `docs/`, `openspec/`):**
   - Paired catalog check on `README.md` (`## Skills`) if updated.
   - Living spec `openspec/specs/epic-delivery/spec.md` (created on archive from this change's delta
     spec `specs/epic-delivery/spec.md`).

### File Changes

| File | Layer | Change |
| :--- | :--- | :--- |
| `skills/sdlc-config/scripts/sdlc_config.py` | SCRIPT | Add `repo.epic_delivery` to `ENUMS` |
| `skills/sdlc-config/references/code-host.md` | SKILL | Add optional `<base>` parameter to `pr-create` |
| `skills/sdlc-config/references/sdlc.template.yaml` | SKILL | Document `repo.epic_delivery` under `repo:` |
| `skills/sdlc-config/references/setup-and-doctor.md` | SKILL | Mention `repo.epic_delivery` in setup unknowns |
| `skills/sdlc-epic-delivery/SKILL.md` | SKILL | Update invariants, Phase 0 resume, Phase 1–2 upfront resolution |
| `skills/sdlc-epic-delivery/references/waves-and-reports.md` | SKILL | Update Phase 3–5 for `single_pr`, `stacked_prs`, `direct`, failure holdback |
| `README.md` + `skills/sdlc-config/SKILL.md` | DOCS / SKILL | Keep paired `sdlc-epic-delivery` catalog description in sync |
| `test/python/test_sdlc_config.py` | TEST | Unit tests for `repo.epic_delivery` enum validation |
| `test/evals/scenarios/epic-delivery-wave-proposal-stop.json` | TEST | Update or add eval scenario for upfront Phase 2 / delivery topology |

### Project Invariants

- **Skills stay project-agnostic:** `repo.epic_delivery` lives in `.agents/sdlc.yaml` and defaults to
  `single_pr` when omitted; no repository-specific value is hardcoded in any skill.
- **Approval gates preserved:** `sdlc-epic-delivery/SKILL.md` keeps its `Part:` line and all 4 gates
  (`research`, `decision`, `plan.approve`, `land`), keeps `ready vs draft` non-skippable in auto mode,
  and writes no code before `plan.approve`.
- **Step 0 intact:** `sdlc-epic-delivery` continues to start with Step 0 and `sdlc_config.py ready`.

## Design Review

### Code paths

```mermaid
flowchart TD
    A["sdlc_config.readiness (skills/sdlc-config/scripts/sdlc_config.py)"]:::changed --> B["sdlc-epic-delivery Phase 0 Resume (skills/sdlc-epic-delivery/SKILL.md)"]:::changed
    B --> C["sdlc-epic-delivery Phase 1-2 Analyze & Clarify (skills/sdlc-epic-delivery/SKILL.md)"]:::changed
    C --> D["Phase 3 Propose & Plan Waves (skills/sdlc-epic-delivery/references/waves-and-reports.md)"]:::changed
    D --> E["Phase 4 Build & Verify All Waves (skills/sdlc-epic-delivery/references/waves-and-reports.md)"]:::changed
    E -->|verification fails or critical decision| F["Hold All Publishing for Phase 0 Resume (skills/sdlc-epic-delivery/references/waves-and-reports.md)"]:::new
    E -->|all waves pass, pr mode| G["code-host pr-create with optional base (skills/sdlc-config/references/code-host.md)"]:::changed
    E -->|all waves pass, direct mode| H["Squash All Subtasks & Single Push (skills/sdlc-epic-delivery/references/waves-and-reports.md)"]:::changed
    G --> I["Phase 5 Epic Report (skills/sdlc-epic-delivery/references/waves-and-reports.md)"]:::changed
    H --> I
    classDef new fill:#e6ffed,stroke:#2ea043,color:#111
    classDef changed fill:#fff8c5,stroke:#d29922,color:#111
```

```text
1. Happy path (pr mode): sdlc_config.readiness [CHANGED] -> Phase 0 Resume [CHANGED] -> Phase 1-2 Analyze & Clarify [CHANGED] -> Phase 3 Propose & Plan Waves [CHANGED] -> Phase 4 Build & Verify All Waves [CHANGED] -> code-host pr-create with optional base [CHANGED] -> Phase 5 Epic Report [CHANGED]
2. Happy path (direct mode): sdlc_config.readiness [CHANGED] -> Phase 0 Resume [CHANGED] -> Phase 1-2 Analyze & Clarify [CHANGED] -> Phase 3 Propose & Plan Waves [CHANGED] -> Phase 4 Build & Verify All Waves [CHANGED] -> Squash All Subtasks & Single Push [CHANGED] -> Phase 5 Epic Report [CHANGED]
3. Mid-Phase 4 failure path: Phase 4 Build & Verify All Waves [CHANGED] -> Hold All Publishing for Phase 0 Resume [NEW]
```

### State machines

| State machine | Where | Status | States added / removed | Transitions added / removed / changed | Who reads it |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Epic delivery Phase 0 resume & Phase 4 lifecycle | `skills/sdlc-epic-delivery/SKILL.md:36` | Changed | + `Built locally (unpushed)`, + `In review (PR open)`; - `Waiting for user (draft Wave 1 stop)` | `Applying -> Built locally (unpushed) -> Published (In review)`; `Applying -> Held (failure)` | `sdlc-epic-delivery` Phase 0 and Phase 4 |

```mermaid
stateDiagram-v2
    [*] --> Open
    Open --> Proposed: Phase 3 OpenSpec commits
    Proposed --> Applying: plan.approve
    Applying --> BuiltLocally: All waves pass verification
    Applying --> Held: 3 fix rounds fail or critical decision
    note right of BuiltLocally: New state before single publish step
    note right of Held: No PRs opened, no push; resume via Phase 0
    BuiltLocally --> InReview: pr mode (single_pr or stacked_prs)
    BuiltLocally --> Done: direct mode (single push)
    InReview --> [*]
    Done --> [*]
```

### Interfaces and implementations

| Interface | Where | Status | Implementations | Callers |
| :--- | :--- | :--- | :--- | :--- |
| `sdlc_config.ENUMS` | `skills/sdlc-config/scripts/sdlc_config.py:103` | Changed | `sdlc_config.readiness` (`skills/sdlc-config/scripts/sdlc_config.py:217`) | Every `sdlc-*` skill Step 0, `test/python/test_sdlc_config.py` |
| `code-host.md pr-create` | `skills/sdlc-config/references/code-host.md:14` | Changed | GitHub (`gh pr create`) and GitLab (`glab mr create`) rows | `integration-pr.md`, `sdlc-ticket-kickoff`, `sdlc-epic-delivery`, `wild-frontend-designer` |

#### `sdlc_config.ENUMS` (changed)
```diff
 ENUMS = {
     "repo.host": ("github", "gitlab", "other"),
     "repo.integration": ("pr", "direct"),
+    "repo.epic_delivery": ("single_pr", "stacked_prs"),
     "tracker.type": ("github", "gitlab", "jira", "linear", "youtrack", "custom", "none"),
```

Backward compatible: `readiness()` validates keys in `ENUMS` only when present (`val is not None`), so existing `.agents/sdlc.yaml` files without `repo.epic_delivery` continue to pass.

#### `code-host.md pr-create` (changed)
```diff
-| `pr-create` | `gh pr create --repo R --base {{repo.default_branch}} --head <branch> --title "<t>" --body-file <file> [--draft]` | `glab mr create --repo R --target-branch {{repo.default_branch}} --source-branch <branch> --title "<t>" --description "$(cat <file>)" [--draft] --yes` |
+| `pr-create` | `gh pr create --repo R --base <base> --head <branch> --title "<t>" --body-file <file> [--draft]` (`<base>` defaults to `{{repo.default_branch}}`) | `glab mr create --repo R --target-branch <base> --source-branch <branch> --title "<t>" --description "$(cat <file>)" [--draft] --yes` (`<base>` defaults to `{{repo.default_branch}}`) |
```

Backward compatible: `<base>` defaults to `{{repo.default_branch}}`, so existing callers that omit `<base>` keep identical behavior.

### SOLID and patterns

| Rule | Result | Evidence |
| :--- | :--- | :--- |
| S | Holds | `sdlc_config.py` validates schema, `code-host.md` abstracts CLI flags, `sdlc-epic-delivery/SKILL.md` routes phases, and `waves-and-reports.md` holds phase mechanics |
| O | Holds | `ENUMS` table in `sdlc_config.py` accepts a new key without modifying `readiness()` logic |
| L | N/A — no new subclass or interface implementation | — |
| I | Holds | Optional `<base>` in `pr-create` adds no requirement for single-PR callers |
| D | Holds | `sdlc-epic-delivery` depends on the `code-host.md` `pr-create` contract rather than hardcoding `gh` or `glab` flags |

**Patterns:** Strategy (`repo.epic_delivery` selects `single_pr` vs `stacked_prs` delivery topology behind the same Phase 4 build-then-publish pipeline); Adapter (`code-host.md` maps `pr-create` with `<base>` to `gh` and `glab`).

### Reuse

| New structure | Existing candidates (how you searched) | Decision | Reason |
| :--- | :--- | :--- | :--- |
| `repo.epic_delivery` enum validation | `ENUMS` dict in `skills/sdlc-config/scripts/sdlc_config.py:103` (read file) | Extend | Reuses existing `readiness()` enum loop with zero new validation code |
| `pr-create` `<base>` option | `pr-create` row in `skills/sdlc-config/references/code-host.md:14` (read file) | Extend | Keeps all host CLI flags in one contract table |
| Epic delivery eval scenario | `test/evals/scenarios/epic-delivery-wave-proposal-stop.json` (grep `sdlc-epic-delivery`) | Extend | Extends existing epic-delivery eval fixture and assertions |

### Blast radius

Not run — recommended: changed interfaces (`sdlc_config.ENUMS` and `code-host.md` `pr-create`) have callers outside this change, and `skills/sdlc-epic-delivery/SKILL.md` is protected by project invariants.

## Decisions

All 11 decisions come directly from SK-82 (`## Decisions`, confirmed in `sdlc-grill` on 2026-12-29):

1. **Ticket decision 1 — Topology (`single_pr` and `stacked_prs`):** support both via `repo.epic_delivery` in `.agents/sdlc.yaml`.
2. **Ticket decision 2 — No auto-merge in `pr` mode:** build all waves first and publish all PRs at once without auto-merging, using the same flow for ready and draft.
3. **Ticket decision 3 — Default and `direct` mode:** default `repo.epic_delivery` to `single_pr` when omitted; in `direct` mode, build and verify all waves locally before squashing and pushing `default_branch` once at the end.
4. **Ticket decision 4 — Upfront Phase 2 questions:** resolve all critical questions (`autonomy.md` section 3), cross-subtask ambiguities, and `ready vs draft` across every open subtask in Phase 2 before entering Phase 3 or 4.
5. **Ticket decision 5 — Multi-parent stacking:** in `stacked_prs`, linearize connected components when a subtask depends on 2 or more earlier subtasks (`main <- A <- B <- C`), while independent chains branch from `main` in parallel.
6. **Ticket decision 6 — Archiving and stages:** archive each subtask's OpenSpec change on its branch before publishing the PR and move subtasks and the epic to stage `review`.
7. **Ticket decision 7 — Project invariants:** keep `skills/sdlc-epic-delivery/SKILL.md` at most 200 lines, preserve all 4 gates (`research`, `decision`, `plan.approve`, `land`) and its `Part:` line, keep `ready vs draft` non-skippable in auto mode, and keep `output_lint.py --kind pr` and `--landing`.
8. **Ticket decision 8 — Contracts and sync:** add `repo.epic_delivery: single_pr | stacked_prs` to `sdlc_config.py` `ENUMS`, add optional `<base>` to `code-host.md` `pr-create`, and keep paired skill catalog files in sync.
9. **Ticket decision 9 — Failure modes:** hold all publishing (no PRs opened, no `default_branch` push) if any subtask fails after 3 fix rounds or hits an unforeseen critical decision mid-Phase 4, keeping local commits for Phase 0 resume; stop and ask if the host refuses `--draft`.
10. **Ticket decision 10 — Rollout and compatibility:** keep `repo.epic_delivery` optional (default `single_pr`) and update Phase 0 resume to recognize both `single_pr` and `stacked_prs` states and skip already-merged subtasks.
11. **Ticket decision 11 — Verifiability:** cover the new behavior with unit tests in `test/python/test_sdlc_config.py`, an eval scenario in `test/evals/scenarios/`, a living OpenSpec spec `openspec/specs/epic-delivery/spec.md`, and all CI checks.

## Risks / Trade-offs

- **Line budget on `skills/sdlc-epic-delivery/SKILL.md`:** adding `single_pr`/`stacked_prs` resume states could push `SKILL.md` past 200 lines -> Mitigation: keep `SKILL.md` as a concise router (currently 61 lines, target under 120 lines) and place detailed Phase 3–5 mechanics in `references/waves-and-reports.md`.
- **Linearized multi-parent chains in `stacked_prs`:** linearizing `A` and `B` before `C` creates a sequential merge order between `A` and `B` -> Mitigation: document clearly in the Phase 3 Epic Proposal table which parent branch each PR targets so the reviewer sees the exact stack order before approving.
- **No auto-merge means open PRs remain in `review`:** subtasks and the epic do not close automatically in `pr` mode -> Mitigation: explicitly show `In review` in the Phase 5 report and list the PR merge order in `Next step`.

## Open Questions

None — all 11 design decisions were confirmed in `sdlc-grill` on 2026-12-29.
