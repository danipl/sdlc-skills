# Proposal: SK-105 Unified State-Aware Session Close-Out

## Why

Ticket: [SK-105](https://github.com/danipl/sdlc-skills/issues/105) (Part of [SK-102](https://github.com/danipl/sdlc-skills/issues/102)).

When a user says `"close the session"`, `"close it"`, `"the work is finished"`, or a synonym after implementing or reviewing work, the current skills leave cleanup and tracker closing incomplete:
- `"close it"` is only wired into `sdlc-pr-review`, not `sdlc-ticket-kickoff` Phase 6.
- Test environment teardown (`stack_stop.py`) only runs inside `sdlc-manual-test` Phase 7.
- Nothing removes `{{research.dir}}` (`.agents/research/`) when a session ends.
- Neither `integration-pr.md` nor `integration-direct.md` checks whether closing a subtask leaves its parent epic with zero remaining open subtasks, so parent epics remain open.

## What Changes

- Define one shared, state-aware **Session close-out** procedure in `skills/sdlc-config/references/integration-pr.md` and `skills/sdlc-config/references/integration-direct.md`:
  1. Tear down any checkout-owned local test stack via `stack_stop.py` (keeping the `foreign_work` critical stop for foreign processes).
  2. Delete the entire `{{research.dir}}` (default `.agents/research/`) folder if it exists.
  3. Perform state-aware publish or land: in `pr` mode with no PR yet, push + open PR (`Closes #<n>`) and set related tickets to `review`; in `pr` mode with an approved open PR (or in `direct` mode), archive OpenSpec, merge/squash, and run `close-done` on related tickets.
  4. Parent epic auto-close: whenever tickets are closed (`close-done`), check tracker `parent` (and `Part of <EPIC-ID>`); if a parent epic has zero open subtasks remaining (via `children` and task list), run `close-done` on the epic too and report it.
- Wire close-out triggers (`"close the session"`, `"close it"`, `"the work is finished"`, and synonyms) into `skills/sdlc-ticket-kickoff/SKILL.md` / `references/implement-and-close.md` (Phase 6) and `skills/sdlc-pr-review/SKILL.md` / `references/review-report.md` (close-out), keeping all frontmatter `triggers` unique across skills.
- Update `skills/sdlc-config/references/research-gate.md` to document that session close-out removes `{{research.dir}}`.
- Add `openspec/specs/session-closeout/spec.md`.

## Out of Scope

- Closing tickets before a PR is merged when opening a brand-new PR in `pr` mode.
- Stopping processes that belong to another checkout without explicit confirmation (`foreign_work`).

## Capabilities

### New Capabilities

- `session-closeout`: Unified, state-aware session close-out flow with test-env teardown, `{{research.dir}}` cleanup, publish-or-land routing, and parent epic auto-close.

### Modified Capabilities

- None.

## Impact

- `skills/sdlc-config/references/integration-pr.md`, `skills/sdlc-config/references/integration-direct.md`, `skills/sdlc-config/references/research-gate.md`
- `skills/sdlc-ticket-kickoff/SKILL.md`, `skills/sdlc-ticket-kickoff/references/implement-and-close.md`
- `skills/sdlc-pr-review/SKILL.md`, `skills/sdlc-pr-review/references/review-report.md`
- `openspec/specs/session-closeout/spec.md`
