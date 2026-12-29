# Proposal: [SK-82] Deliver whole epic at once in sdlc-epic-delivery

## Why

Today, `sdlc-epic-delivery` stops after Wave 1 whenever pull requests are opened as draft or blocked by `REVIEW_REQUIRED`, leaving dependent waves unimplemented. In `direct` mode, each wave pushes to `default_branch` right away, which can leave a half-delivered epic if a later wave fails, and critical questions on subtasks can leak past Phase 2 into later phases.

## What Changes

- Add optional enum `repo.epic_delivery` (`single_pr` | `stacked_prs`, default `single_pr`) in `skills/sdlc-config/scripts/sdlc_config.py` and document it in `skills/sdlc-config/references/sdlc.template.yaml` and `skills/sdlc-config/references/setup-and-doctor.md`.
- Add an optional `<base>` branch parameter (defaulting to `{{repo.default_branch}}`) to `pr-create` in `skills/sdlc-config/references/code-host.md` for GitHub (`--base`) and GitLab (`--target-branch`).
- Update `skills/sdlc-epic-delivery/SKILL.md` (at most 200 lines) and `skills/sdlc-epic-delivery/references/waves-and-reports.md`:
  - Resolve all critical questions (`autonomy.md` section 3), cross-subtask ambiguities, and `ready vs draft` across all open subtasks upfront in Phase 2 before entering Phase 3 or 4.
  - Build and verify all waves before publishing (both `pr` and `direct` modes).
  - In `pr` mode, publish all PRs at once without auto-merging, using the same flow for ready and draft (only `--draft` differs): `single_pr` publishes one epic branch and one PR closing all subtasks and the epic; `stacked_prs` publishes one PR per subtask and linearizes connected multi-parent components (`main <- A <- B <- C`) while independent chains branch from `main` in parallel.
  - Archive each subtask's OpenSpec change on its branch before publishing the PR, and move subtasks and the epic to stage `review`.
  - In `direct` mode, build and verify all waves locally, then squash-commit all subtasks and push `default_branch` once at the end.
  - Hold all publishing on mid-Phase 4 verification failure (after 3 fix rounds) or unforeseen critical decision, keeping local commits for Phase 0 resume; update Phase 0 resume to recognize both `single_pr` and `stacked_prs` states and skip already-merged subtasks.
- Keep `README.md` (`## Skills`) and `skills/sdlc-config/SKILL.md` (`## Skill family`) paired files in sync if the skill summary changes.
- Add unit tests for `repo.epic_delivery` in `test/python/test_sdlc_config.py`, add or update an eval scenario in `test/evals/scenarios/`, and add living OpenSpec capability spec `openspec/specs/epic-delivery/spec.md`.

## Out of Scope

- Auto-merging PRs or cascading rebases/retargets after Wave 1 merges in `stacked_prs` mode.
- Creating a separate epic integration branch that subtask PRs target alongside a separate epic PR.
- Changing single-ticket `sdlc-ticket-kickoff` or `integration-pr.md` single-ticket `Publish` archiving behavior.

## Drift Reconciliation

None — all target files (`sdlc_config.py`, `code-host.md`, `sdlc.template.yaml`, `sdlc-epic-delivery/SKILL.md`, `waves-and-reports.md`, `test_sdlc_config.py`, `test/evals/scenarios/`) match SK-82 as written on 2026-12-29.

## Capabilities

### New Capabilities

- `epic-delivery`: End-to-end epic delivery workflow covering upfront Phase 2 clarification, build-all-before-publish across `pr` (`single_pr` and `stacked_prs`) and `direct` modes, OpenSpec archiving before PR publish, failure holdback, and Phase 0 resume.

### Modified Capabilities

- None

## Impact

- Ticket: [SK-82](https://github.com/danipl/sdlc-skills/issues/82)
- Config schema and validator: `skills/sdlc-config/scripts/sdlc_config.py`, `skills/sdlc-config/references/sdlc.template.yaml`, `skills/sdlc-config/references/setup-and-doctor.md`
- Code host contract: `skills/sdlc-config/references/code-host.md`
- Epic delivery skill: `skills/sdlc-epic-delivery/SKILL.md`, `skills/sdlc-epic-delivery/references/waves-and-reports.md`
- Paired skill catalog (if summary updated): `README.md` (`## Skills`) and `skills/sdlc-config/SKILL.md` (`## Skill family`)
- Tests and evals: `test/python/test_sdlc_config.py`, `test/evals/scenarios/`
