# Design

## Context

Builds on SK-71 (dynamic context manifest, `SKILL_LINES_BASELINE`) and SK-72 (validated agent-first router + `references/` pattern from `sdlc-ticket-kickoff`). All 5 Define skills exceed the 200-line router cap and carry long templates or checklists inline.

## Goals / Non-Goals

**Goals:**
- Rewrite all 5 Define `SKILL.md` files to `<=200` lines and descriptions `<=500` chars using terse agent-first Markdown, with no Mermaid diagrams in `SKILL.md`.
- Preserve every gate (`config.write`, `decision`, `ticket.create`, `ticket.update`, `research`), critical decision category, `Part:` line, Step 0 config gate, `output-standard.md`, and `ticket-decisions.md` in `sdlc-ticket-audit`.
- Keep `skills/sdlc-config/SKILL.md` `## Skill family` paired with `README.md` `## Skills`.
- Remove all 5 skills from `SKILL_LINES_BASELINE` and `sdlc-config` from `DESCRIPTION_BASELINE` in `test/check_skills.py`.

**Non-Goals:**
- Modifying `skills/sdlc-config/scripts/*.py` or changing `README.md` `## Skills`.
- Migrating Execute or Evaluate skills.

## Layer-by-Layer Changes

### 1. SKILL (`skills/sdlc-{config,grill,ticket-create,ticket-research,ticket-audit}/`)
- `skills/sdlc-config/SKILL.md`: compress setup, update, doctor, and shared-files table; keep `## Skill family` in sync with `README.md` `## Skills`; move setup/update interview details to `references/setup-and-update.md` if needed.
- `skills/sdlc-grill/SKILL.md`: keep interview rules, gate `decision`, and branch list inline; move the Decision Record template and branch details to `references/decision-record.md`.
- `skills/sdlc-ticket-create/SKILL.md`: keep workflow, quality gate, and `close-done` procedure inline; move ticket body and epic/subtask templates to `references/ticket-templates.md`.
- `skills/sdlc-ticket-research/SKILL.md`: keep embedded vs standalone routing and read-only rules inline; move the Context Brief template to `references/context-brief-template.md`.
- `skills/sdlc-ticket-audit/SKILL.md`: keep research gate, `ticket-decisions.md` contradiction guard, decision matrix, and `ticket.update` gate inline; move the full audit report skeleton and ADR/epic checklists to `references/audit-report.md`.

### 2. TEST (`test/`)
- `test/check_skills.py`: remove `sdlc-config`, `sdlc-grill`, `sdlc-ticket-create`, `sdlc-ticket-research`, and `sdlc-ticket-audit` from `SKILL_LINES_BASELINE`, and remove `sdlc-config` from `DESCRIPTION_BASELINE`.

### Invariants Check
- **Invariant 1 (Project-agnostic):** all project values come from `.agents/sdlc.yaml`.
- **Invariant 2 (Approval gates):** `config.write`, `decision`, `ticket.create`, `ticket.update`, and `research` remain inline and unchanged.
- **Invariant 3 (Step 0):** every skill except `sdlc-config` links `step0.md` and names `sdlc_config.py ready --skill <name>`.

## Design Review

N/A — internal skill wording and reference split for 5 Define skills; no code path, public interface, or state machine changes.

## Decisions

- **Ticket decision 1 (Epic 2 — Writing style):** Use structured terse agent-first Markdown with no narrative prose and no Mermaid diagrams in `SKILL.md`.
- **Ticket decision 2 (Epic 3, 6 — Phase routing and failure modes):** Keep each `SKILL.md` `<=200` lines with inline gates/invariants and explicit `MUST read` triggers to `references/`.
- **Ticket decision 3 (Epic 4 — Project invariants):** Preserve `config.write`, `decision`, `ticket.create`, `ticket.update`, `research`, critical decision categories, and `Part:` lines.

## Risks / Trade-offs

- **Paired file drift on `skills/sdlc-config/SKILL.md` `## Skill family`** -> leave the `## Skill family` table content untouched so it stays paired with `README.md` `## Skills`.

## Open Questions

None.
