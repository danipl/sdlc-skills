# Ticket Create — Body & Report Templates

## 1. Ticket body template (`$SCRATCH/body.md`)

```markdown
## Problem

<what is wrong / what is needed>

## Goal

<what the ticket intends to achieve>

## Scope

- <in scope item 1>
- <in scope item 2>

## Out of Scope

- <not covered item 1>

## Dependencies

- <ticket ids this needs first, or "None">

## Decisions

Confirmed in `sdlc-grill` on <YYYY-MM-DD>. Kickoff treats each row as a confirmed decision.

| # | Topic | Decision |
| :--- | :--- | :--- |
| 1 | <branch or topic> | <the decision, one testable sentence> |

(include `## Decisions` only when an `sdlc-grill` Decision Record exists)

## Open Questions

- <deferred question> — answer before <kickoff | implementation | release>
(include `## Open Questions` only when deferred questions exist)

## Definition of Done

- <criterion 1 — testable>
- <criterion 2 — testable>
```

Chat report rule (sections 2–3): omit optional analysis sections that do not apply; keep `TL;DR`,
required facts, `## Decisions`, and the final `Next step` line. The ticket body template above is unchanged.

## 2. Single ticket report

```markdown
# Ticket Created: [<ID>] <Summary>

> **TL;DR** — DONE: <what happened, one sentence>. **You need to:** <one action, or "nothing">.

| Field | Value |
| :--- | :--- |
| **Ticket** | [<ID> — <Summary>](<ID-URL>) |
| **Type** | Feature / Bug / Task / Docs |
| **Stage** | `<backlog stage>` |
| **Assignee** | Unassigned (verified) |
| **Quality Gate** | `PASS` (all sections + fields verified) |

## Scope & Objective
- **Problem & Goal:** <1-2 sentences.>
- **Key Deliverables:** <2-3 bullets from DoD.>

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| <one line each; with none, write only `N/A — no decisions`> | <You / Agent / Agent (auto) / Deferred> | <file or section> |

**Next step:** <e.g. "audit it with `sdlc-ticket-audit`" or "start it with `sdlc-ticket-kickoff <ID>`">.
```

## 3. Epic and subtasks report

```markdown
# Epic Created: [Epic] <Code> — <Title> [<ID>]

> **TL;DR** — DONE: <what happened, one sentence>. **You need to:** <one action, or "nothing">.

| Field | Value |
| :--- | :--- |
| **Epic** | [<ID> — [Epic] <Code> — <Title>](<ID-URL>) |
| **Epic Code** | `<Code>` |
| **Stage** | `<backlog stage>` |
| **Subtasks Created** | `<N>` |
| **Links** | `<N>` subtasks linked and verified |
| **Quality Gate** | `PASS` (all unassigned, fields set) |

## Linked Subtasks
| Code | Ticket | Layer | Summary | Link |
| :--- | :--- | :--- | :--- | :--- |
| `<Code>.1` | [<ID-a>](<url>) | `<LAYER>` | <Summary> | linked (PASS) |

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| <one line each; with none, write only `N/A — no decisions`> | <You / Agent / Agent (auto) / Deferred> | <file or section> |

**Next step:** audit decision coverage with `sdlc-ticket-audit`, then start subtask 1 with `sdlc-ticket-kickoff <ID-a>` or the whole epic with `sdlc-epic-delivery`.
```
