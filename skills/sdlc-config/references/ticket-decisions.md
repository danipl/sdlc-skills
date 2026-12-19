# Ticket decisions — the confirmed-decision table

Used by `sdlc-grill`, `sdlc-ticket-create`, `sdlc-ticket-kickoff`, `sdlc-ticket-audit`, and
`sdlc-epic-delivery` (through the kickoff rules). A decision the user confirmed in Define must stay
marked as confirmed until Evaluate, so no later session changes it without asking.

## 1. The table in the ticket

A ticket built from an `sdlc-grill` Decision Record has this section, after `## Dependencies`:

```markdown
## Decisions

Confirmed in `sdlc-grill` on <YYYY-MM-DD>. Kickoff treats each row as a confirmed decision.

| # | Topic | Decision |
|---|-------|----------|
| 1 | <branch or topic> | <the decision, one testable sentence> |
```

- **Rows:** every row of the Decision Record's Confirmed Decisions and Accepted Defaults, numbered
  from 1. Write each decision as one sentence that a reader can check against a plan.
- **Only with a Decision Record.** A ticket written without one has no `## Decisions` section.
- Deferred Questions do not go here: they go to `## Open Questions`.
- An epic keeps its own table. A subtask repeats only the rows that apply to it, with the epic row
  number (`Epic 7`) in the Topic column.

## 2. Kickoff enforces it

1. **Phase 1:** read the table. Each row is a confirmed decision, in the critical category
   `confirmed_decision` of [`autonomy.md`](autonomy.md). No table: write `Confirmed decisions: none
   listed` in the analysis and continue as before.
2. **Phase 3.5 and the Phase 4.3 validation loop:** compare the plan with every row. When the plan
   would contradict a row, or the code makes a row impossible, stop with a
   [Decision Brief](decision-brief.md) titled `### Decision <n> (critical: confirmed_decision): <row
   topic>` that quotes the row. Auto mode stops here too.
3. **Phase 4.2:** `design.md` Decisions names the rows the plan implements, as `Ticket decision <n>`.
4. **After the user answers:** if the user changes a row, update the ticket's table (tracker `edit`)
   and say so in the report. Never change a row without the user's answer.

## 3. Audit checks it

`sdlc-ticket-audit` reports a problem when the ticket's Scope, Out of Scope, or Definition of Done
contradicts a row of its own `## Decisions` table. The problem names the row number and the line.
A ticket without the table passes this check as `N/A`.
