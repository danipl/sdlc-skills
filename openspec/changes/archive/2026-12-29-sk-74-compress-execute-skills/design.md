# Design

## Context

Builds on SK-71 (dynamic context manifest, `SKILL_LINES_BASELINE`), SK-72 (pilot router pattern), and SK-73 (Define skills). `sdlc-epic-delivery` and `wild-frontend-designer` are the remaining 2 Execute skills over 200 lines.

## Goals / Non-Goals

**Goals:**
- Rewrite `skills/sdlc-epic-delivery/SKILL.md` and `skills/wild-frontend-designer/SKILL.md` as terse agent-first routers (`<=200` lines, description `<=500` chars, no Mermaid in `SKILL.md`).
- Move phase details and report templates into skill-local `references/*.md` with explicit `MUST read` triggers.
- Preserve every gate (`research`, `decision`, `plan.approve`, `ticket.create`, `land`), `Part:` line, Step 0 gate, `output-standard.md`, and `output_lint.py --kind pr` in `sdlc-epic-delivery`.
- Remove both skills from `SKILL_LINES_BASELINE` and `wild-frontend-designer` from `DESCRIPTION_BASELINE` in `test/check_skills.py`.

**Non-Goals:**
- Changing helper scripts under `skills/*/scripts/`.
- Migrating Evaluate skills (SK-75).

## Layer-by-Layer Changes

### 1. SKILL (`skills/sdlc-epic-delivery/`, `skills/wild-frontend-designer/`)
- `skills/sdlc-epic-delivery/SKILL.md`: thin router keeping Step 0, gates (`research`, `decision`, `plan.approve`, `land`), `output-standard.md`, `output_lint.py --kind pr`, Phase 0 resume table, phase routing triggers, and invariants. Split wave proposal, wave apply/landing, and epic report templates into `skills/sdlc-epic-delivery/references/waves-and-reports.md`.
- `skills/wild-frontend-designer/SKILL.md`: thin router keeping Step 0, gates (`ticket.create`, `land`), `output-standard.md`, live-session loop rules, triage criteria, and explicit `MUST read` triggers. Split promotion, memory, and close-out procedures into `skills/wild-frontend-designer/references/promotion-and-closeout.md`.

### 2. TEST (`test/`)
- `test/check_skills.py`: remove `sdlc-epic-delivery` and `wild-frontend-designer` from `SKILL_LINES_BASELINE`, and remove `wild-frontend-designer` from `DESCRIPTION_BASELINE`.

### Invariants Check
- **Invariant 1 (Project-agnostic):** all repo, tracker, UI, and stack settings come from `.agents/sdlc.yaml`.
- **Invariant 2 (Approval gates):** `research`, `decision`, `plan.approve`, `ticket.create`, and `land` remain inline and unchanged.
- **Invariant 3 (Step 0):** both skills link `step0.md` and name `sdlc_config.py ready --skill <name>`.

## Design Review

N/A — internal skill wording and reference split for 2 Execute skills; no code path, public interface, or state machine changes.

## Decisions

- **Ticket decision 1 (Epic 2 — Writing style):** Use structured terse agent-first Markdown with no narrative prose and no Mermaid in `SKILL.md`.
- **Ticket decision 2 (Epic 3, 6 — Phase routing and failure modes):** Keep each `SKILL.md` `<=200` lines with inline gates/invariants and explicit `MUST read` triggers to `references/`.
- **Ticket decision 3 (Epic 4 — Project invariants):** Preserve `research`, `decision`, `plan.approve`, `ticket.create`, `land`, critical decision categories, and `Part:` lines.

## Risks / Trade-offs

- **Living-spec guard on `sdlc-epic-delivery`** -> keep `output_lint.py --kind pr` explicitly named in `skills/sdlc-epic-delivery/SKILL.md` so `check_skills.py` passes.

## Open Questions

None.
