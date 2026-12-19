# Proposal

## Why

[SK-23](https://github.com/danipl/sdlc-skills/issues/23), part of epic [SK-19](https://github.com/danipl/sdlc-skills/issues/19).
Decisions confirmed in `sdlc-grill` lose their status on the way to kickoff. `sdlc-ticket-create`
keeps only Deferred Questions as their own section; confirmed decisions become prose in Problem, Goal,
and Scope. A later kickoff reads such a sentence as a detail and may change it. The critical category
`confirmed_decision` does not stop it, because the agent does not know the decision was confirmed.

## What Changes

- New shared reference `skills/sdlc-config/references/ticket-decisions.md`: the `## Decisions` table
  format, how grill fills it, how kickoff enforces it, and how audit checks it.
- `sdlc-ticket-create`: a `## Decisions` section in the ticket body, copied from the Decision Record's
  Confirmed Decisions and Accepted Defaults. Only when a Decision Record exists.
- `sdlc-grill` Phase 5: Confirmed Decisions and Accepted Defaults map to the ticket's `## Decisions` table.
- `sdlc-ticket-kickoff`: reads the table; each row is a `confirmed_decision` (critical). A plan that
  contradicts a row stops and asks, also in auto mode. `design.md` cites the rows it implements.
- `design-review.md`: the `design.md` Decisions list cites ticket decision rows by number.
- `sdlc-ticket-audit`: reports a ticket whose Scope contradicts its own Decisions table.
- A ticket with no table works as before: "no confirmed decisions listed".

## Capabilities

### New Capabilities

- `ticket-decisions`: the confirmed-decision table in tickets and how the skills keep it.

### Modified Capabilities

None.

## Impact

- Files: `skills/sdlc-config/references/ticket-decisions.md` (new), `skills/sdlc-ticket-create/SKILL.md`,
  `skills/sdlc-grill/SKILL.md`, `skills/sdlc-ticket-kickoff/SKILL.md`, `skills/sdlc-ticket-audit/SKILL.md`,
  `skills/sdlc-config/references/design-review.md`.
- Builds on [SK-22](https://github.com/danipl/sdlc-skills/issues/22): the kickoff line budget and the Part lines.
- Out of scope: a separate decision log file; changes to `sdlc-pr-review` or `sdlc-pr-triage`; a new critical category.
