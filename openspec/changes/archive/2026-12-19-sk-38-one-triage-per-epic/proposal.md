# Proposal

## Why

[SK-38](https://github.com/danipl/sdlc-skills/issues/38), part of epic [SK-35](https://github.com/danipl/sdlc-skills/issues/35).
`sdlc-epic-delivery` opens one PR per subtask, so `sdlc-pr-triage` runs once per subtask. In the epic
#19 run, 4 of 5 subtask PRs came back `HUMAN_REVIEW`, and the user was stopped 4 times after already
accepting the whole epic plan. The unit of work the user accepted is the epic.

## What Changes

- `sdlc-epic-delivery` with `{{repo.integration}}` = `pr`: an epic branch (`{{repo.branch_pattern}}`
  with type `epic`) is created from the default branch. Subtask branches start from it.
- Each subtask lands on the epic branch as one squash commit (`{{repo.squash_title_pattern}}`), after
  an automatic `sdlc-pr-review` of the branch and the verification gate. No PR, no triage, and no
  human stop per subtask.
- After the last subtask: one epic PR from the epic branch to the default branch. Its body uses the
  SK-36 format for the whole epic, with one short part per subtask, and passes `--kind pr`. Then one
  `sdlc-pr-triage` run, and one human stop when the verdict is `HUMAN_REVIEW`.
- The epic PR is merged with `rebase`, so the default branch keeps one commit per subtask (one
  changelog line each). When the host does not allow rebase merges, it uses `{{repo.merge_method}}`.
- Ready or draft is asked once, for the epic PR. A draft epic PR no longer stops the run after wave 1.
- Tickets: a subtask moves to `review` when it lands on the epic branch, and closes when the epic PR
  merges (with the epic).
- Phase 0 resume finds the epic branch, the subtasks already on it, and the epic PR.
- `integration.md` and `sdlc-pr-triage`: the triage target for an epic is the epic PR.
- `{{repo.integration}}` = `direct`: unchanged.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `epic-delivery`: adds the epic branch, the epic PR, and one triage per epic (the capability is
  created by SK-37).

## Impact

- Files: `skills/sdlc-epic-delivery/SKILL.md`, `skills/sdlc-config/references/integration.md`,
  `skills/sdlc-pr-triage/SKILL.md`.
- An epic in `pr` mode stops the user once for the plan and once for the epic PR, instead of once per
  subtask PR.
- The human merge decision moves from each subtask PR to the epic PR; no gate is removed.
