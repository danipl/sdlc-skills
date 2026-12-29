# Spec Delta: epic-delivery

## Purpose

Defines how `sdlc-epic-delivery` resolves questions upfront, builds and verifies every wave before publishing, and publishes an epic at once in `pr` (`single_pr` or `stacked_prs`) or `direct` mode.

## ADDED Requirements

### Requirement: Repository config supports epic delivery topology

`sdlc_config.py` SHALL accept an optional `repo.epic_delivery` enum with allowed values `single_pr` and `stacked_prs`. When `repo.epic_delivery` is omitted, `sdlc-epic-delivery` SHALL default to `single_pr`. Invalid values SHALL fail `sdlc_config.py ready`.

#### Scenario: Omitted epic_delivery defaults to single_pr

- **WHEN** `.agents/sdlc.yaml` omits `repo.epic_delivery`
- **THEN** `sdlc_config.py ready --skill sdlc-epic-delivery` prints `RESULT READY` and `sdlc-epic-delivery` uses `single_pr`

#### Scenario: Valid epic_delivery values pass readiness

- **WHEN** `.agents/sdlc.yaml` sets `repo.epic_delivery` to `single_pr` or `stacked_prs`
- **THEN** `sdlc_config.py ready --skill sdlc-epic-delivery` prints `RESULT READY`

#### Scenario: Invalid epic_delivery value fails readiness

- **WHEN** `.agents/sdlc.yaml` sets `repo.epic_delivery` to `branch_per_wave`
- **THEN** `sdlc_config.py ready` reports `NOT_READY repo.epic_delivery:` and exits with code 1

### Requirement: Code host pr-create accepts an optional base branch

The `pr-create` operation in `code-host.md` SHALL accept an optional `<base>` branch parameter that defaults to `{{repo.default_branch}}`. On GitHub it SHALL pass `--base <base>`, and on GitLab it SHALL pass `--target-branch <base>`.

#### Scenario: Default base branch when omitted

- **WHEN** a skill invokes `pr-create` without a custom `<base>`
- **THEN** `pr-create` targets `{{repo.default_branch}}` using `--base {{repo.default_branch}}` on GitHub or `--target-branch {{repo.default_branch}}` on GitLab

#### Scenario: Custom base branch for stacked pull requests

- **WHEN** `sdlc-epic-delivery` invokes `pr-create` in `stacked_prs` mode with `<base>` set to the parent subtask branch
- **THEN** `pr-create` targets that parent branch using `--base <parent-branch>` on GitHub or `--target-branch <parent-branch>` on GitLab

### Requirement: Upfront Phase 2 resolution across all open subtasks

`sdlc-epic-delivery` SHALL resolve critical questions (`autonomy.md` section 3), cross-subtask ambiguities, and the `ready vs draft` PR choice across all open subtasks in Phase 2. Auto mode SHALL use the existing recommendation when clear, honor a prior user answer, and keep explicit `autonomy.gates` `ask` overrides; no clear recommendation SHALL stop.

#### Scenario: Critical questions and ready vs draft asked once in Phase 2

- **WHEN** an epic has open subtasks with critical ambiguities in `pr` mode and ready/draft requires a user answer
- **THEN** Phase 2 presents Decision Briefs for those questions and asks `Ready for review` vs `Draft` before writing OpenSpec proposals in Phase 3

#### Scenario: Auto mode uses a clear ready vs draft recommendation

- **WHEN** an epic in `pr` mode has no subtask ambiguities, auto mode is enabled, and the existing recommendation logic selects ready or draft
- **THEN** Phase 2 records the recommended choice before entering Phase 3 without asking ready vs draft

#### Scenario: No clear recommendation stops in auto mode

- **WHEN** auto mode has no clear ready/draft recommendation and the user has not stated a choice
- **THEN** Phase 2 stops with critical category `no_clear_recommendation` before entering Phase 3

#### Scenario: Ask override still asks ready vs draft

- **WHEN** auto mode is enabled with `autonomy.gates.land: ask` and ready/draft is unresolved
- **THEN** Phase 2 asks `Ready for review` vs `Draft` before entering Phase 3

### Requirement: Build and verify all waves before publishing in pr mode

In `pr` mode, `sdlc-epic-delivery` SHALL build and verify every wave before publishing any PR, without auto-merging, using the same flow for ready and draft PRs (differing only by `--draft`). Each subtask's OpenSpec change SHALL be archived on its branch before publishing, and subtasks plus the epic SHALL move to stage `review`.

#### Scenario: Single PR topology publishes one epic PR

- **WHEN** `repo.epic_delivery` is `single_pr` (or omitted) and all waves pass verification
- **THEN** `sdlc-epic-delivery` builds all waves on one epic branch, archives each subtask OpenSpec change on that branch, lints the PR body and landing title, opens one PR closing all subtasks and the epic, and sets subtasks and the epic to stage `review`

#### Scenario: Stacked PRs topology linearizes multi-parent components

- **WHEN** `repo.epic_delivery` is `stacked_prs`, subtask C depends on both A and B, and independent chain D has no dependency on A, B, or C
- **THEN** `sdlc-epic-delivery` linearizes the connected component as `main <- A <- B <- C` while branching D from `main` in parallel, archives each subtask's OpenSpec change on its branch, and opens one PR per subtask targeting its parent branch without auto-merging

#### Scenario: Draft PRs follow the same full-epic flow

- **WHEN** the user chooses `Draft` in Phase 2 for a multi-wave epic
- **THEN** `sdlc-epic-delivery` builds and verifies all waves and opens all PRs with `--draft` rather than stopping after Wave 1

### Requirement: Build and verify all waves before pushing in direct mode

In `direct` mode, `sdlc-epic-delivery` SHALL build and verify every wave locally before landing any commit on `{{repo.default_branch}}`. Once all waves pass verification, it SHALL archive each subtask change, squash-commit each subtask onto `{{repo.default_branch}}` in wave order, push `{{repo.default_branch}}` once, and close all subtasks and the epic.

#### Scenario: Multi-wave epic in direct mode pushes once

- **WHEN** `repo.integration` is `direct` and a 2-wave epic passes all verification gates locally
- **THEN** `sdlc-epic-delivery` squashes all subtasks onto `{{repo.default_branch}}` and pushes `{{repo.default_branch}}` once at the end

### Requirement: Hold all publishing on failure and resume across topologies

If any subtask fails verification after 3 fix rounds or hits an unforeseen critical decision during Phase 4, `sdlc-epic-delivery` SHALL hold all publishing (no PRs opened, no `{{repo.default_branch}}` push) and keep local commits for Phase 0 resume. If the code host refuses `--draft`, it SHALL stop and ask the user. Phase 0 resume SHALL recognize both `single_pr` and `stacked_prs` states and skip already-merged subtasks.

#### Scenario: Mid-Phase 4 failure holds all publishing

- **WHEN** Wave 2 fails verification after 3 fix rounds after Wave 1 passed locally
- **THEN** `sdlc-epic-delivery` opens no PRs and makes no push to `{{repo.default_branch}}`, leaves Wave 1 commits local, and reports the failure for Phase 0 resume

#### Scenario: Host refuses draft flag

- **WHEN** `pr-create` fails because the code host does not support `--draft`
- **THEN** `sdlc-epic-delivery` stops without creating a ready PR and asks whether to create ready PRs or stop

#### Scenario: Phase 0 resume skips already-merged subtasks

- **WHEN** Phase 0 runs on a partially merged `stacked_prs` epic or an in-progress `single_pr` epic branch
- **THEN** Phase 0 skips subtasks already merged on `{{repo.default_branch}}`, recognizes remaining local branches or the epic branch, and resumes from the first incomplete state
