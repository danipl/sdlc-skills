# Proposal: [SK-94] Ask for auto mode at the start of a session

## Why

A user who does not mention auto mode gets manual mode without being asked ([SK-94](https://github.com/danipl/sdlc-skills/issues/94)). Auto mode also ends with the current task, so the user turns it on again for each task. One project rule says that auto mode may skip "only" two question groups, which contradicts the gate table in `autonomy.md`.

## What Changes

- A signal in the user's words sets the mode with no question.
- Without a signal, a skill that needs approval asks one Yes / No question before any other question.
- A saved `autonomy.auto_mode: true` skips the question. CI runs never ask.
- The mode lasts for the whole session and passes to skills called by other skills.
- `sdlc-grill` accepts auto mode when the user calls it directly.
- The project rule says that auto mode passes the routine gates listed in `autonomy.md` section 2.
- `sdlc-epic-delivery` no longer lists `auto-mode` as a trigger.

## Out of Scope

- New values for `autonomy.auto_mode`, or a change to its default (`false`).
- Changes to the critical decision categories or to the `autonomy.gates` overrides.
- Reinstalling the installed skill copies.

## Drift

None. `origin/main` at `aadab95` matches the ticket.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `autonomy`: how the mode is resolved, how long it lasts, and which gates it passes.

## Impact

Shared references, `sdlc_config.py ready` output, two `SKILL.md` files, project rules, README, and tests. The installer does not change.
