---
name: "sdlc-ticket-audit"
description: "Audit an existing ticket, epic, or subtask before work starts ('audit <ID>', 'revisa el ticket', 'revisa el ADR', 'is this ticket still needed', 'should this be an epic', '/sdlc-ticket-audit'). Checks real code and OpenSpec state, then decides (1) keep/update/close and (2) single ticket vs epic + subtasks sized for one agent session, plus links, ADR coverage, invariants, and confirmed decisions. Read-only until approved. Not a post-creation review, nor for creating (sdlc-ticket-create) or building (sdlc-ticket-kickoff)."
user-invocable: true
triggers:
  - "audit ticket"
  - "audit tickets"
  - "revisa el ticket"
  - "revisa los tickets"
  - "revisa el adr"
  - "review the tickets"
  - "cross-check adr"
  - "verifica los subtasks"
  - "is this ticket still needed"
  - "should this be an epic"
  - "/sdlc-ticket-audit"
---

# SDLC Ticket Audit

Part: Define · Guards: `ticket.update`, `research` · [Principles](../sdlc-config/references/principles.md)

## Step 0 (mandatory, before anything else)

Follow [`../sdlc-config/references/step0.md`](../sdlc-config/references/step0.md):
1. Run `python3 -I <config>/scripts/sdlc_config.py ready --skill sdlc-ticket-audit`. If `NOT_READY`, stop and hand off to `sdlc-config`.
2. Load only files listed in `LOAD:` lines from `ready`.
3. Follow [`../sdlc-config/references/output-standard.md`](../sdlc-config/references/output-standard.md).

## Invariants

- **Read-only before approval:** only the Context Brief (research gate) may be written before user approves proposed changes (gate `ticket.update`). Closing without work or dropping subtasks is critical (`close_without_work`) and always stops even in auto mode.
- **One ticket/subtask = one OpenSpec change:** never run mutating `openspec` commands (`new`, `archive`, `init`, `update`) during audit.
- **Confirmed decisions guard:** check Scope, Out of Scope, and DoD against every row of the ticket's `## Decisions` table ([`../sdlc-config/references/ticket-decisions.md`](../sdlc-config/references/ticket-decisions.md)).
- **Evidence required:** every status (`Done`, `Partly done`, `Not started`, `Conflicts`, `Unclear`) cites `file:line`, commit, spec, or ticket id.

## Audit workflow

1. **Read ticket(s) & research gate:** detect mode — Single ticket, Epic (`children` + task list), or Subtask (`parent` + siblings) — and read linked ADRs (`read-adr` or `{{adr.path}}`). Run [`../sdlc-config/references/research-gate.md`](../sdlc-config/references/research-gate.md) (gate `research`, once for an epic).
2. **Check reality today:** start from Context Brief if present; inspect code (CodeGraph if `.codegraph/` exists, else grep/reads), read-only OpenSpec CLI (`openspec context`, `list --specs`, `show`, `list --json`, `list --archived`, `status`, `validate --strict`), `git log --all --grep "<ID>"`, and tracker `search` for duplicates. Assign one status per Scope/DoD item or subtask.
3. **Decision 1 — Keep, Update, or Close** (stronger wins: `CLOSE` > `UPDATE` > `KEEP`):
   - `CLOSE`: already done (e.g. archived change), duplicate, replaced by later ADR/spec, cost > concrete benefit, or false code assumption. Never delete an active OpenSpec change; ask user.
   - `UPDATE`: goal valid, but text has stale paths, partial completion, spec conflicts (`MODIFIED`/`REMOVED` needed), untestable DoD, missing required sections, or wrong dependencies. List exact `before -> after` edits (plus `/opsx:update` if an active change exists).
   - `KEEP`: all items `Not started`, clear, testable, aligned.
4. **Decision 2 — Sizing** (skip if `CLOSE`): target one focused agent session (context window = working memory). Split when `>=2` separate outcomes, required delivery order, ADR-level shared decision, or `>=2` signals exceed limits (`>12` files changed, `>20` files read, `>=3` heavy layers, `>=3` spec capabilities, `>15` tasks). Existing epic verdicts: `KEEP STRUCTURE`, `SPLIT <subtask>`, `MERGE <subtasks>`, `COLLAPSE TO SINGLE TICKET`. Proposed subtasks use `<EpicCode>.<n> <LAYER>: <Summary>`.
5. **10 consistency checks (never drop a row; use `N/A` with reason):** (1) Required sections, (2) Subtask links, (3) ADR ticket list, (4) ADR decision coverage, (5) Dependencies, (6) Contradictions, (7) Project rules (`invariants`, `paired_files`, `data_model`, `ui`, `i18n`), (8) OpenSpec alignment, (9) OpenSpec change state, (10) Confirmed decisions (`ticket-decisions.md`).
6. **Report & STOP:** **MUST read** [`references/audit-report.md`](references/audit-report.md) before writing the report. Write to `$SCRATCH/sdlc-ticket-audit-report.md`, lint with `output_lint.py --kind report`, fix every `ERROR`, and send verbatim.
7. **Apply approved changes (only after approval / auto `ticket.update`, never auto-closing `close_without_work`):** snapshot bodies to `$SCRATCH/audit-snapshot-<id>.json` first -> apply approved `edit` / `/opsx:update` / `close-done` / `close-not-planned` / `sdlc-ticket-create` restructure / `link-child` / ADR edits -> verify via `read` & `children` and report results.
