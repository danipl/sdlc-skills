---
name: "sdlc-ticket-create"
description: "Use this skill whenever a user wants to create, log, or track a task, bug, epic, or subtask in the project tracker (GitHub Issues, GitLab Issues, Jira, Linear, YouTrack, or another board) — e.g. 'Create ticket', 'Create task', 'Create epic', 'Log bug', 'Crear ticket/tarea/épica', 'vamos a crear un ticket', '/sdlc-ticket-create'. Writes Problem / Goal / Scope / Out of Scope / Definition of Done + a single-fenced AI Agent Prompt, sets type, epic and stage fields from .agents/sdlc.yaml, keeps tickets unassigned, runs an automatic quality gate, and supports epic + subtask hierarchies. Also the authoritative procedure for closing a ticket as done. Not for auditing existing tickets (sdlc-ticket-audit)."
user-invocable: true
triggers:
  - "create ticket"
  - "crear ticket"
  - "create task"
  - "crear tarea"
  - "create epic"
  - "crear epica"
  - "vamos a crear un ticket"
  - "vamos a crear una tarea"
  - "vamos a crear una epica"
  - "log bug"
  - "/sdlc-ticket-create"
metadata:
  language_policy: "Tickets in project.artifact_language; conversation in the user's language"
---

# SDLC Ticket Create

Part: Define · Guards: `ticket.create` · [Principles](../sdlc-config/references/principles.md)

> **Step 0 (mandatory, before anything else):** follow
> [`../sdlc-config/references/step0.md`](../sdlc-config/references/step0.md). It starts with the
> configuration gate: `sdlc_config.py ready --skill sdlc-ticket-create`. When the result is `NOT_READY`, stop,
> hand off to `sdlc-config`, and resume this request when the config is ready.
>
> **Output standard (mandatory):** every output follows
> [`../sdlc-config/references/output-standard.md`](../sdlc-config/references/output-standard.md):
> the fixed report skeleton (title, TL;DR with a status, facts table, fixed sections, `Next step` or
> `Recommendation` last), plain English, no AI slop, and findings as What / Why it matters / Fix.
> Lint artifacts, report files, and commit messages with `output_lint.py` before writing or sending them.

Standard workflow for creating tickets, epics, and subtasks in the project tracker
(`{{tracker.type}}`, ids `{{tracker.key_prefix}}-<n>`). Tracker commands are the **operations** of the
tracker adapter loaded at Step 0 (`create`, `edit`, `link-child`, …).

> [!NOTE]
> **Audit vs creation:** checking an existing ticket or epic — is it still needed, is it the right
> size, are subtask links and ADR coverage correct — is
> [`sdlc-ticket-audit`](../sdlc-ticket-audit/SKILL.md). When you choose between a single ticket and
> an epic, use its sizing rules (its section 4).

---

## 1. Before creating

For complex features or epics:

0. **Grill first when undecided:** if the request still has open design decisions, run
   [`sdlc-grill`](../sdlc-grill/SKILL.md) first and build the ticket from its Decision Record. Its
   confirmed decisions and accepted defaults become the ticket's `## Decisions` table.
1. **Explore existing specs:** `openspec list --specs` and `openspec show "<spec>" --type spec` for
   the capabilities the ticket touches, so the requirements match the current architecture.
2. **Check the project rules** that apply: `{{rules.invariants}}`, `{{rules.paired_files}}`,
   `{{rules.commit_groups}}`, `{{rules.data_model}}`, `{{rules.ui}}`, and `{{i18n.rule}}` when
   `{{i18n.enabled}}`. Name the ones that apply in the ticket's Constraints.
3. **Look for duplicates:** tracker `search` with 2–3 key words. If one exists, say so and recommend
   updating it instead.
4. **Confirm with the requester** in one proposal with your suggested value for each field:
   - **Title:** short, names the problem and scope.
   - **Body:** Problem, Goal, Scope, Out of Scope, Definition of Done, AI Agent Prompt.
   - **Type:** feature (default), bug, task, or docs (mapped by the adapter).
   - **Stage:** `backlog` unless the requester asks otherwise.
   - **Priority:** only when the tracker has a priority field (Jira, Linear, YouTrack) or `priority_labels` is set.

   End with `**Recommendation:** create as proposed — <reason>`, so the requester only confirms or
   corrects. This is gate `ticket.create` (`../sdlc-config/references/autonomy.md`): in auto mode,
   create as proposed and say so in one line.

---

## 2. Epic and subtask naming

### 2.1 Epic: `[Epic] <Code> — <Title>`

- **Format:** `[Epic] <Code> — <Title>` (for example `[Epic] U1 — Responsive tabletop UI`).
- **Code:** a domain letter and a sequential number (`G1`, `U1`, `U2`, `N1`).
- **Backlog check (mandatory):** before creating an epic, run tracker `list-epics` and pick a code that
  is not used yet.

### 2.2 Subtask: `<EpicCode>.<n> <LAYER>: <Summary>`

- `<EpicCode>`: the parent epic code (`U1`).
- `<n>`: sequential, starting at `1`.
- `<LAYER>`: one `code` from `{{layers}}` (its `desc` says what belongs there).
- Order subtasks by the order of `{{layers}}` and by dependency.
- Example (layers `PROTO`, `BE`, `FE`, `TEST`):
  - `G2.1 PROTO: Add short-game setting to the lobby protocol`
  - `G2.2 BE: Engine — end the game at 7 districts in short mode`
  - `G2.3 FE: Lobby — host toggle for short game + copy`
  - `G2.4 TEST: End-to-end test for the 7-district finish`

---

## 3. Description structure

Write the body in `{{project.artifact_language}}`. Write it to a file first (`$SCRATCH/body.md`), so
quotes and code blocks stay intact.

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
|---|-------|----------|
| 1 | <branch or topic> | <the decision, one testable sentence> |

(optional section: include only when an `sdlc-grill` Decision Record exists; rows are its Confirmed
Decisions and Accepted Defaults — see [`ticket-decisions.md`](../sdlc-config/references/ticket-decisions.md))

## Open Questions

- <deferred question> — answer before <kickoff | implementation | release>
  (optional section: include only when an `sdlc-grill` Decision Record has deferred questions)

## Definition of Done

- <criterion 1 — testable>
- <criterion 2 — testable>

---

## AI Agent Prompt

<single fenced block — see the format rules>
```

- For a subtask, add `Part of <EPIC-ID>` (`Part of #<n>` for GitHub / GitLab Issues) near the top of the body.
- For a docs-only or tooling-only ticket with no behavior change, add `skip_specs: true` and the
  reason in Scope, so kickoff writes an OpenSpec change without delta specs.
- **AI Agent Prompt:** follow
  [`../sdlc-config/references/ai-agent-prompt.md`](../sdlc-config/references/ai-agent-prompt.md)
  ("Ticket version"). One fenced block, 4-space indentation inside, always last.

### Fields

| Concept | How |
| :--- | :--- |
| Type | adapter mapping (GitHub / GitLab / Linear: a type label; Jira: issue type; YouTrack: Type field) — always set |
| Epic | GitHub / GitLab: epic label + `[Epic]` title; Jira: issue type Epic; Linear: parent issue or project; YouTrack: `[Epic]` title. Title always `[Epic] <Code> — <Title>` |
| Stage | `backlog` (GitHub labels: no stage label) |
| Assignee | **never set** when `{{tracker.keep_unassigned}}`; if the tracker assigned someone, run `unassign` at once |
| Extra / required fields | YouTrack `fields.extra`, Jira `required_fields`: set each to its default unless the requester says otherwise |

---

## 4. Quality gate (mandatory, right after creation)

Read the ticket back (tracker `read`) and check:

1. A valid id (`<ID>`) and URL came back.
2. Type, epic marker (for epics), and stage are as expected.
3. Assignee is empty (when `keep_unassigned`).
4. The body has `Problem`, `Goal`, `Scope`, `Out of Scope`, `Definition of Done`, and the
   `AI Agent Prompt` in one fenced block at the end.

If any check fails, fix it with tracker `edit` / `unassign` and read it back again.

---

## 5. Closing a ticket (authoritative procedure)

Other skills call this after the work lands (see `../sdlc-config/references/integration.md`) or
after a release:

1. Tracker `close-done` (it clears the stage labels / sets the `done` stage).
2. Read it back and confirm it is closed / in the `done` stage.

To close **without** doing the work (duplicate, won't do): tracker `close-not-planned` with a comment
that gives the reason and the evidence.

---

## 6. Epic with subtasks

1. Classify the subtasks by layer (`{{layers}}` codes).
2. Create the epic first, so you have its id.
3. Create the subtasks (in parallel with sub-agents when the harness supports them and there are
   many; otherwise one after another). Each gets its own quality gate.
4. Link each subtask to the epic with tracker `link-child`, and verify with tracker `children`.
   Keep a task list in the epic body (`- [ ] <child id> <title>`).
5. Recommend `sdlc-ticket-audit` on the epic to check link counts and ADR decision coverage.

---

## 7. Reports (always this format)

### Single ticket

```markdown
# Ticket Created: [<ID>] <Summary>

> **TL;DR** — DONE: <what happened, one sentence>. **You need to:** <one action, or "nothing">.

| Field | Value |
| :--- | :--- |
| **Ticket** | [<ID> — <Summary>](<ID-URL>) |
| **Type** | Feature / Bug / Task / Docs |
| **Stage** | `<backlog stage>` |
| **Assignee** | Unassigned (verified) |
| **Quality Gate** | `PASS` (all sections + single-fenced AI Agent Prompt + fields verified) |

## Scope & Objective
- **Problem & Goal:** <1–2 sentences.>
- **Key Deliverables:** <2–3 bullets from the Definition of Done.>

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| <one line each; with none, write only `N/A — no decisions` under the heading> | <You / Agent / Agent (auto) / Deferred> | <file or section> |

**Next step:** <e.g. "audit it with `sdlc-ticket-audit`" or "start it with `sdlc-ticket-kickoff <ID>`">.
```

### Epic and subtasks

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
| **Quality Gate** | `PASS` (all unassigned, fields set, AI Agent Prompts formatted) |

## Linked Subtasks
| Code | Ticket | Layer | Summary | Link |
| :--- | :--- | :--- | :--- | :--- |
| `<Code>.1` | [<ID-a>](<url>) | `<LAYER>` | <Summary> | linked (PASS) |

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| <one line each; with none, write only `N/A — no decisions` under the heading> | <You / Agent / Agent (auto) / Deferred> | <file or section> |

**Next step:** audit decision coverage with `sdlc-ticket-audit`, then start subtask 1 with `sdlc-ticket-kickoff <ID-a>` or the whole epic with `sdlc-epic-delivery`.
```

### Remote channel

When the request came from a remote channel (`{{communication.channels}}`), send only a short
confirmation: the ticket link and a one-line summary.
