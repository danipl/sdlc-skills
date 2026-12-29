# Design

## Context

Builds on SK-71 (`sdlc_config.py ready` dynamic context manifest, split `integration-pr.md` / `integration-direct.md`, and `SKILL_LINES_BASELINE` ratchet). `skills/sdlc-ticket-kickoff/SKILL.md` is 496 lines and mixes all 6 phases plus report templates into one file. Splitting it into a thin router plus phase references establishes the pilot pattern for SK-73 through SK-75.

## Goals / Non-Goals

**Goals:**
- Reduce `skills/sdlc-ticket-kickoff/SKILL.md` to `<=180` lines and its frontmatter description to `<=500` chars.
- Move detailed phase steps and report templates into `skills/sdlc-ticket-kickoff/references/` with explicit `MUST read` boundary triggers.
- Cut typical startup token load (Step 0 manifest + `SKILL.md` + active phase ref) by at least 45% from the ~18.2k-token baseline.
- Verify behavioral parity via `test/evals/run_evals.py --backend claude --skill sdlc-ticket-kickoff`.

**Non-Goals:**
- Changing approval gates, `confirmed_decision` checks, or report format contracts.
- Migrating any other skill.

## Layer-by-Layer Changes

### 1. SKILL (`skills/sdlc-ticket-kickoff/`)
- `skills/sdlc-ticket-kickoff/SKILL.md`: thin router (`<=180` lines) keeping frontmatter (`description <=500` chars), `Part: Define, Execute · Guards: research, decision, plan.approve, design.blast_radius, land`, Step 0 config gate (`step0.md`, `sdlc_config.py ready --skill sdlc-ticket-kickoff`), `output-standard.md`, `ticket-decisions.md`, `confirmed_decision`, `output_lint.py --kind pr`, Phase 0 resume table, and explicit `MUST read` phase triggers.
- `skills/sdlc-ticket-kickoff/references/analyze-and-plan.md`: Phases 1 through 4 (read ticket, research gate, branch prep, codebase alignment, optional grill, OpenSpec proposal + validation + design check).
- `skills/sdlc-ticket-kickoff/references/kickoff-report.md`: Phase 5 report skeleton (with `## 4. Design Review`, `## Decisions`, and approval stop options) loaded only right before writing the report.
- `skills/sdlc-ticket-kickoff/references/implement-and-close.md`: Phases 5.5 and 6 (re-validation, implementation, verification gate, landing choice, PR lint with `output_lint.py --kind pr`, and close-out).

### 2. TEST (`test/`)
- `test/check_skills.py`: remove `sdlc-ticket-kickoff` from `SKILL_LINES_BASELINE` and `DESCRIPTION_BASELINE`.
- Run `test/evals/run_evals.py --backend claude --skill sdlc-ticket-kickoff` before and after the rewrite and record measured token counts and eval pass/fail results in the PR body.

### Invariants Check
- **Invariant 1 (Project-agnostic):** all repo, tracker, and command values come from `.agents/sdlc.yaml`.
- **Invariant 2 (Approval gates):** `research`, `decision`, `plan.approve`, `design.blast_radius`, and `land` remain inline in `SKILL.md` and unchanged in behavior.
- **Invariant 3 (Step 0):** `step0.md` and `sdlc_config.py ready --skill sdlc-ticket-kickoff` stay at the top of `SKILL.md`.

## Design Review

N/A — internal skill wording and phase-reference split for `sdlc-ticket-kickoff`; no code path, public interface, or state machine changes.

## Decisions

- **Ticket decision 1 (Epic 1 — Outcome and scope):** Achieve `>=45%` startup token reduction on `sdlc-ticket-kickoff` as the pilot before migrating the other 12 skills.
- **Ticket decision 2 (Epic 2 — Writing style):** Use structured terse agent-first Markdown with imperative rules, compact tables, no narrative prose, and no Mermaid in `SKILL.md`.
- **Ticket decision 3 (Epic 3 — Phase routing):** Keep `SKILL.md` as a thin router (`<=180` lines) and place phase instructions and report templates in `skills/sdlc-ticket-kickoff/references/`.
- **Ticket decision 4 (Epic 4, 6 — Invariants and failure modes):** Keep all gates, critical categories, `Part:` line, `ticket-decisions.md`, `confirmed_decision`, and `output_lint.py --kind pr` inline with explicit `MUST read` phase triggers.
- **Ticket decision 5 (Epic 8 — Verifiability):** Run before/after behavioral evals via `test/evals/run_evals.py` and record measured token savings.
- **Keep existing `report-diagrams.md` untouched:** `skills/sdlc-ticket-kickoff/references/report-diagrams.md` already exists and is linked from `design-review.md`; new phase files live alongside it.

## Risks / Trade-offs

- **Agent skipping a split phase file** -> place explicit `MUST read references/<file>.md before ...` lines at every phase boundary in `SKILL.md` and verify with live evals.

## Open Questions

None.
