# Proposal: [SK-88] Replace post-creation audit handoff with implementation sessions

## Why

[SK-88](https://github.com/danipl/sdlc-skills/issues/88), subtask C2.3 of epic SK-85, removes immediate post-creation audit recommendations. The audit skill examines existing tickets, code, and OpenSpec state, while a newly created ticket can remain in backlog until a teammate starts it. Close-out should instead propose a new session for first-subtask implementation or epic delivery without starting work automatically.

## What Changes

- Remove immediate post-creation audit recommendations from `sdlc-ticket-create` close-out guidance and its report templates; propose a new `sdlc-ticket-kickoff` session for the first subtask or `sdlc-epic-delivery` for the epic.
- Clarify `sdlc-grill` implementation handoff and `sdlc-ticket-audit` scope: audit examines existing tickets, not newly created backlog tickets.
- Update paired catalog descriptions if the audit description changes; update the README Define diagram only if it contains a post-creation audit recommendation.
- Add focused static checks for handoff text and paired catalog synchronization. Runtime behavior does not change.

### Out of Scope

- Chat output changes covered by SK-86 and auto-mode gate changes covered by SK-87.
- Forced implementation, automatic ticket stage changes, AR-10, and armarally.
- Living spec edits; no delta specs are written.

## Drift Reconciliation

This is wave 3 after SK-86 and SK-87. The plan describes code after both land and preserves their chat-report and auto-mode changes. Shared README and catalog edits must coordinate with those changes rather than revert them. No ADR applies.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None.

`skip_specs: true` — this change updates documentation, skill-routing text, and focused static checks only; no living spec requirement changes.

## Impact

Affected layers: `SKILL`, `DOCS`, and `TEST`. Ticket-create, grill, audit, paired catalog files, and focused tests are affected. Step 0, approval gates, confirmed decisions, and project invariants remain active. Tickets stay in backlog and unassigned until a teammate starts them. No runtime API, data, UI, or dependency changes.
