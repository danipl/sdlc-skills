---
name: "sdlc-ticket-create"
description: "Create, log, or track a task, bug, epic, or subtask in the project tracker (GitHub, GitLab, Jira, Linear, YouTrack, or custom) — e.g. 'Create ticket', 'Create epic', 'Log bug', 'Crear ticket', '/sdlc-ticket-create'. Writes Problem/Goal/Scope/Out of Scope/DoD, sets fields from .agents/sdlc.yaml, keeps tickets unassigned, runs a read-back quality gate, and provides the authoritative close-done procedure. Not for auditing existing tickets (sdlc-ticket-audit)."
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

## Step 0 (mandatory, before anything else)

Follow [`../sdlc-config/references/step0.md`](../sdlc-config/references/step0.md):
1. Run `python3 -I <config>/scripts/sdlc_config.py ready --skill sdlc-ticket-create`. If `NOT_READY`, stop and hand off to `sdlc-config`.
2. Load only files listed in `LOAD:` lines from `ready`.
3. Follow [`../sdlc-config/references/output-standard.md`](../sdlc-config/references/output-standard.md).

Use the Step 0 tracker adapter operations (`create`, `edit`, `read`, `search`, `list-epics`, `link-child`, `children`, `unassign`, `close-done`, `close-not-planned`). For auditing existing tickets or sizing decisions, see [`sdlc-ticket-audit`](../sdlc-ticket-audit/SKILL.md).

## 1. Before creating (gate `ticket.create`)

1. If design decisions are open, run [`sdlc-grill`](../sdlc-grill/SKILL.md) first; map its Confirmed Decisions and Accepted Defaults into `## Decisions` ([`../sdlc-config/references/ticket-decisions.md`](../sdlc-config/references/ticket-decisions.md)).
2. Check touched living specs (`openspec list --specs`, `openspec show`), applicable project rules (`{{rules.*}}`, `{{i18n.rule}}`), and duplicates (`search` with 2–3 keywords; if found, recommend updating it instead).
3. Propose Title, Body summary, Type (`feature`/`bug`/`task`/`docs`), Stage (`backlog`), and Priority (if supported) in one message ending with `**Recommendation:** create as proposed — <reason>`. Wait for confirmation (gate `ticket.create`; auto mode creates as proposed and logs one line).

## 2. Epic & subtask naming

- **Epic:** `[Epic] <Code> — <Title>` (e.g. `[Epic] U1 — Responsive UI`). Run `list-epics` first to pick an unused `<Code>`.
- **Subtask:** `<EpicCode>.<n> <LAYER>: <Summary>` where `<LAYER>` is a code from `{{layers}}`, ordered by layer and dependency. Add `Part of <EPIC-ID>` near the top of the body.
- For docs/tooling tickets with no behavior change, add `skip_specs: true` and the reason in Scope.

## 3. Create, link & quality gate

**MUST read** [`references/templates-and-reports.md`](references/templates-and-reports.md) before writing `$SCRATCH/body.md` or emitting the creation report.

1. Write the body in `{{project.artifact_language}}` to `$SCRATCH/body.md` and lint with `output_lint.py --kind ticket`.
2. Create via tracker `create` with Type, Epic marker (if epic), Stage (`backlog`), required fields, and **unassigned** when `{{tracker.keep_unassigned}}` (run `unassign` immediately if auto-assigned).
3. **Quality gate (mandatory):** read back via tracker `read` and verify valid `<ID>`/URL, type/epic/stage fields, unassigned, and all required sections (`Problem`, `Goal`, `Scope`, `Out of Scope`, `Functional & Non-Functional Requirements`, `Technical Context`, `Definition of Done`). Fix via `edit`/`unassign` and re-read until PASS.
4. **Epic with subtasks:** create epic first -> create subtasks (each with quality gate) -> link each via `link-child` and verify via `children` -> keep `- [ ] <child id> <title>` checklist in epic body -> keep tickets in `backlog` and propose a new session for first-subtask implementation (`sdlc-ticket-kickoff`) or whole-epic delivery (`sdlc-epic-delivery`).
5. Emit the Single Ticket or Epic Created report (lint with `output_lint.py --kind report`). For remote channels (`{{communication.channels}}`), send only link + one-line summary.

## 4. Closing a ticket (authoritative procedure)

- **Done:** run tracker `close-done` (clears stage labels / sets `done`), then read back to confirm closed.
- **Not planned / duplicate:** comment reason + evidence (`Duplicate of <ID>`), then run tracker `close-not-planned`.
