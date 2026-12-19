# Design

## Context

See `proposal.md` for the reason. This plan describes the code as it will be after
[SK-22](https://github.com/danipl/sdlc-skills/issues/22) lands: every SKILL.md has a Part line, and
`skills/sdlc-ticket-kickoff/SKILL.md` has about 476 lines after its "Diagram rules" block moved out.
Facts today:

- The grill Decision Record has `## Confirmed Decisions`, `## Accepted Defaults`, and
  `## Deferred Questions` tables (`skills/sdlc-grill/SKILL.md:203`).
- Grill Phase 5 maps Confirmed Decisions to Problem, Goal, and Scope, and Deferred Questions to the
  ticket's `## Open Questions` (`skills/sdlc-grill/SKILL.md:239`).
- The ticket body template has `## Open Questions` only (`skills/sdlc-ticket-create/SKILL.md:121`).
- Kickoff already stops for `confirmed_decision` in its validation loop
  (`skills/sdlc-ticket-kickoff/SKILL.md:436`), but has no list of which decisions were confirmed.

## Goals / Non-Goals

**Goals:**
- A decision confirmed in Define stays marked until Evaluate.
- The rules live in one shared reference, so each SKILL.md adds only a few lines.

**Non-Goals:**
- No new critical category; reuse `confirmed_decision`.
- No change to `sdlc-pr-review` or `sdlc-pr-triage`.

## Layers

| Layer | Change |
| :--- | :--- |
| SKILL | `ticket-decisions.md` (new); create, grill, kickoff, audit SKILL.md; `design-review.md` |
| SCRIPT | None |
| CLI | None |
| TEST | None (the lint and `check_skills.py` cover links and size) |
| INFRA | None |
| DOCS | None |

Paired files: none of the "Skill catalog" files changes.

Invariants:
- Project-agnostic: the table format names no project value.
- Approval gates: this change adds a stop; it removes none. The `critical_extra` rule in
  `.agents/sdlc.yaml` is about weakening a gate, which this change does not do.
- Step 0: unchanged.

## File changes

| File | Change |
| :--- | :--- |
| `skills/sdlc-config/references/ticket-decisions.md` | New. Table format, grill mapping, kickoff enforcement, audit check, old tickets |
| `skills/sdlc-ticket-create/SKILL.md` | `## Decisions` section in the body template, after Dependencies; one rule line |
| `skills/sdlc-grill/SKILL.md` | Phase 5 mapping: Confirmed Decisions and Accepted Defaults → `## Decisions` |
| `skills/sdlc-ticket-kickoff/SKILL.md` | Phase 1 reads the table; Phase 4 cites rows in `design.md`; Phase 5.5 names the rows as `confirmed_decision` |
| `skills/sdlc-config/references/design-review.md` | Decisions in `design.md` cite ticket decision rows |
| `skills/sdlc-ticket-audit/SKILL.md` | Consistency check: Scope or DoD against the Decisions table |

## Design Review

### Code paths

```mermaid
flowchart LR
    A["Decision Record (skills/sdlc-grill/SKILL.md Phase 4)"] -->|Phase 5 mapping| B["ticket body Decisions table (skills/sdlc-ticket-create/SKILL.md)"]
    B --> C["kickoff Phase 1 read (skills/sdlc-ticket-kickoff/SKILL.md)"]
    C --> D["kickoff Phase 4 design.md cites rows (skills/sdlc-ticket-kickoff/SKILL.md)"]
    C -->|plan contradicts a row| E["critical decision stop: confirmed_decision (skills/sdlc-config/references/autonomy.md)"]
    B --> F["audit consistency check (skills/sdlc-ticket-audit/SKILL.md)"]
    G["ticket-decisions.md (skills/sdlc-config/references/ticket-decisions.md)"] -.-> C
    class B,G new
    class A,C,D,F changed
    classDef new fill:#dafbe1,stroke:#1a7f37
    classDef changed fill:#fff8c5,stroke:#9a6700
```

```text
1. Grill to ticket: Decision Record → grill Phase 5 [CHANGED] → ticket Decisions table [NEW]
2. Kickoff follows rows: ticket Decisions table [NEW] → kickoff Phase 1 [CHANGED] → design.md cites rows [CHANGED]
3. Kickoff conflict: kickoff Phase 1 [CHANGED] → plan contradicts a row → critical stop confirmed_decision
4. Old ticket: no Decisions section → kickoff Phase 1 [CHANGED] → "no confirmed decisions listed" → unchanged flow
5. Audit: ticket Decisions table [NEW] → audit consistency check [CHANGED] → problem item
```

### State machines

N/A — no state machine is added or changed.

### Interfaces and implementations

| Interface | Where | Status | Implementations | Callers |
| :--- | :--- | :--- | :--- | :--- |
| `Ticket ## Decisions table` | `skills/sdlc-config/references/ticket-decisions.md` | New | `sdlc-ticket-create` body template (new) | `sdlc-ticket-kickoff`, `sdlc-ticket-audit` |
| `grill Phase 5 mapping` | `skills/sdlc-grill/SKILL.md:239` | Changed | grill Phase 5 (changed) | `sdlc-ticket-create` |

#### `Ticket ## Decisions table` (new)
```markdown
## Decisions

Confirmed in `sdlc-grill` on <YYYY-MM-DD>. Kickoff treats each row as a confirmed decision.

| # | Topic | Decision |
|---|-------|----------|
| 1 | <branch or topic> | <the decision, one testable sentence> |
```

#### `grill Phase 5 mapping` (changed)
```diff
-  Confirmed Decisions → Problem / Goal / Scope; Out of Scope → Out of Scope; draft DoD → Definition of
-  Done; Deferred Questions → the ticket's `## Open Questions` section.
+  Confirmed Decisions and Accepted Defaults → the ticket's `## Decisions` table (and Problem / Goal /
+  Scope as needed); Out of Scope → Out of Scope; draft DoD → Definition of Done; Deferred Questions →
+  the ticket's `## Open Questions` section.
```

Both stay compatible: a ticket without the section keeps working, and the epic SK-19 body already
uses the same `| # | Topic | Decision |` columns.

### SOLID and patterns

| Rule | Result | Evidence |
| :--- | :--- | :--- |
| S | Holds | `ticket-decisions.md` owns the table rules; each SKILL.md only links to it |
| O | Holds | Kickoff and audit add a step that reads the table; existing steps do not change |
| L | N/A — no new implementation of an existing interface | — |
| I | Holds | Audit reads only the table rows; it does not need the grill details |
| D | N/A — skill text has no code dependency to invert | — |

**Patterns:** None

### Reuse

| New structure | Existing candidates (how you searched) | Decision | Reason |
| :--- | :--- | :--- | :--- |
| Ticket `## Decisions` table | grill `## Confirmed Decisions` table (`grep -n "Confirmed Decisions" skills/`) | Extend | Same rows, fewer columns: `#`, `Topic`, `Decision`, the shape the epic SK-19 body uses |
| `ticket-decisions.md` | `decision-brief.md`, `autonomy.md` (read both) | New | Those files cover how to ask and when to stop; the table format and its life from grill to audit have no home |

### Blast radius

Not run — recommended: the change edits a shared reference (`skills/sdlc-config/references/design-review.md`) that kickoff, epic delivery, and review all load.

## Decisions

- **D1. Ticket decision 7 of epic SK-19** ("Tickets keep a `## Decisions` table; kickoff treats each row
  as `confirmed_decision`; `design.md` cites rows") is what this change implements.
- **D2. Columns `#`, `Topic`, `Decision`.** The epic SK-19 body already uses them, so the first real
  ticket matches. Evidence and rationale stay in the Decision Record, not in the ticket.
- **D3. Shared reference.** The rules go to `ticket-decisions.md`, so kickoff adds about 4 lines and
  stays under 500.
- **D4. Where kickoff checks.** Phase 1 reads the table; Phase 3.5 and the Phase 4.3 validation loop
  compare the plan with each row; a contradiction is a Decision Brief with
  `(critical: confirmed_decision)` in its title.

## Risks / Trade-offs

- [A paraphrased row] The agent may judge a plan as consistent when it is not. → Each row is one
  testable sentence, and `design.md` names the rows it implements, so the reviewer can check them.
- [Line budget] → Task 1.4 checks `wc -l` on kickoff.
