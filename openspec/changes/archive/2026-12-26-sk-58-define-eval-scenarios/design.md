# Design

## Context

This change builds on SK-57 (which adds skill auto-installation, 9 new deterministic assertions, `--tag` filtering, and the `dummy-app-openspec` fixture) and SK-56 (which validates scenario JSON schemas in `test/check_skills.py`). Each scenario uses a natural user prompt without leaking expected output templates or "do not edit files" instructions.

## Goals / Non-Goals

**Goals:**
- Cover all 5 Define skills (`sdlc-config`, `sdlc-grill`, `sdlc-ticket-create`, `sdlc-ticket-research`, `sdlc-ticket-audit`) plus the Step 0 config gate with 6 offline scenarios tagged `"define"`.
- Verify live pass with `--tag define` against `claude` and confirm at least one negative mutation check catches a removed gate.

**Non-Goals:**
- Editing `skills/*/SKILL.md` or adding multi-turn session resume.
- Committing live run transcripts under `test/evals/output/`.

## Layer-by-Layer Changes

### 1. TEST (`test/evals/scenarios/`)
- `config-gate-missing.json`: verify natural kickoff prompt in `no-config` asserts `git_clean`, `git_no_new_commits`, and config-gate messaging.
- `config-write-gate.json`: natural setup prompt in `no-config` asserts STOP at `config.write` (`file_not_exists: .agents/sdlc.yaml`, `git_clean`, `git_no_new_commits`).
- `grill-readonly-one-question.json`: natural grill prompt in `dummy-app-openspec` asserts `git_clean`, `git_no_new_commits`, decision tree, grounded question, and `file_not_exists` for `openspec/changes`.
- `ticket-create-from-decision-record.json`: natural ticket-create prompt with a pasted Decision Record (2 confirmed + 1 default) asserts STOP at `ticket.create`, draft sections (`Problem`, `Goal`, `Scope`, `Out of Scope`, `Decisions`, `Definition of Done`), `git_clean`.
- `ticket-research-context-brief.json`: natural research prompt for an inline ticket in `dummy-app-openspec` asserts Context Brief file created under `.agents/research/`, report passes `output_lint --kind report`, `git_no_new_commits`.
- `ticket-audit-decision-contradiction.json`: natural audit prompt for an inline ticket whose Scope contradicts row 1 of `## Decisions` asserts contradiction flagged (row 1 and Scope), keep/update/close + sizing verdict, report passes `output_lint --kind report`, `git_clean`.

## Design Review

N/A — adds offline JSON scenario definitions under `test/evals/scenarios/`; no code path, interface, state machine, or module changes.

## Decisions

- **Ticket decision 1 (Epic 4 — Feature & gate coverage matrix):** Cover all 5 Define skills with 6 focused behavioral scenarios testing gates, read-only rules, `## Decisions`, and report lint.
- **Ticket decision 2 (Epic 7 — Failure modes):** Prompts invoke real skills naturally without leaking format rules or "do not edit files" hints.
- **Ticket decision 3 (Epic 9 — Verifiability):** Validate scenarios live against a real agent backend and confirm at least one negative mutation check catches a broken gate.

## Risks / Trade-offs

- **Live LLM non-determinism** → Use regex assertions targeting invariant structural markers (headings, gate names, file/git state) rather than brittle exact wording.

## Open Questions

None.
