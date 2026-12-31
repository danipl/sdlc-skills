# `sdlc-ticket-create`

Create, log, link, verify, and close tasks, bugs, epics, and subtasks across any supported tracker (`github`, `gitlab`, `jira`, `linear`, `youtrack`, or `custom`).

| Field | Value |
| :--- | :--- |
| **Part** | Define |
| **Guards** | `ticket.create` |
| **Triggers** | `create ticket`, `crear ticket`, `create task`, `create epic`, `log bug`, `/sdlc-ticket-create` |
| **Source** | [`SKILL.md`](../../skills/sdlc-ticket-create/SKILL.md) · [`templates-and-reports.md`](../../skills/sdlc-ticket-create/references/templates-and-reports.md) |

## Goals delivered

```text
Goals delivered by sdlc-ticket-create:
- Check duplicates, touched living specs, and project rules before proposing a new ticket.
- Run sdlc-grill first when design decisions are open, mapping confirmed decisions into ## Decisions.
- Enforce standard epic/subtask naming ([Epic] <Code> — <Title> and <EpicCode>.<n> <LAYER>: <Summary>).
- Create tickets in standard markdown structure (Problem, Goal, Scope, Out of Scope, Dependencies, Decisions, Open Questions, DoD) in backlog and unassigned.
- Verify every created ticket with a mandatory read-back quality gate (valid ID/URL, fields, unassigned, required sections).
- Link epic subtasks via link-child, verify via children, and maintain the epic checklist.
- Provide the authoritative close-done and close-not-planned procedures used by other skills.
```

## Structured output

### Ticket body template (`$SCRATCH/body.md`)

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

### Single ticket created report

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

**Next step:** leave it in backlog until ready, or start a new session with `sdlc-ticket-kickoff <ID>`.
```

### Epic and subtasks created report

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

**Next step:** leave in backlog until ready, or start a new session for subtask 1 with `sdlc-ticket-kickoff <ID-a>` or for the whole epic with `sdlc-epic-delivery`.
```

## Workflow & gates

- **Before creating (`ticket.create`):** run `sdlc-grill` if needed, check living specs and duplicates, propose title/body/type/stage/priority and wait for confirmation (auto mode creates as proposed and logs one line).
- **Create & verify:** lint body with `output_lint.py --kind artifact`, create unassigned, read back and fix until quality gate passes.
- **Close procedures:** `close-done` (clear stage labels / set `done` + read back) or `close-not-planned` (comment reason/evidence + close).
