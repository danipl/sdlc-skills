---
name: sdlc-ticket-kickoff
description: "Start, analyze, plan, implement, approve, or resume a single ticket (GitHub, GitLab, Jira, Linear, YouTrack, or inline). Runs Phase 0 resume, branches from the default branch, checks code and spec drift, writes and validates the OpenSpec change before approval, then implements and closes out (manual test, archive, PR or direct squash). Not for hands-on testing (sdlc-manual-test) or whole epics (sdlc-epic-delivery)."
user-invocable: true
triggers:
  - "analyze"
  - "analiza"
  - "let's do"
  - "vamos a hacer"
  - "work on"
  - "trabajar en"
  - "implement"
  - "implementar"
  - "start"
  - "empezar"
  - "haz el ticket"
  - "proceed"
  - "approve"
  - "aprobado"
  - "continue"
  - "continúa"
  - "resume"
  - "close the session"
  - "the work is finished"
  - "cierra la sesión"
  - "/sdlc-ticket-kickoff"
metadata:
  language_policy: "Analysis, code, and plans in project.artifact_language; conversation in the user's language"
---

# SDLC Ticket Kickoff & Alignment

Part: Define, Execute · Guards: `research`, `decision`, `plan.approve`, `design.blast_radius`, `land` · [Principles](../sdlc-config/references/principles.md)

## Step 0 (mandatory, before anything else)

Follow [`../sdlc-config/references/step0.md`](../sdlc-config/references/step0.md):
1. Run `python3 -I <config>/scripts/sdlc_config.py ready --skill sdlc-ticket-kickoff` (`<config>` = `../sdlc-config/`). If `NOT_READY`, stop, emit `Config Needed`, and hand off to `sdlc-config`.
2. Load only the files listed in `LOAD:` lines from `ready`.
3. Follow [`../sdlc-config/references/output-standard.md`](../sdlc-config/references/output-standard.md) for all outputs.

`<BASE>` = `{{repo.remote}}/{{repo.default_branch}}`. `<change>` = `{{openspec.change_name}}` (lowercase, e.g. `cd-5-short-game-toggle`). `$SCRATCH` = session scratchpad (`$TMPDIR` fallback).

## Invariants

- **No application code before approval (gate `plan.approve`):** before explicit **Proceed**, only write the Context Brief (Phase 1), switch/create the ticket branch (Phase 2), write `openspec/changes/<change>/` (Phase 4), and commit those plan files locally (no push).
- **Files are the source of truth:** after Phase 4, the OpenSpec change files are the plan; every later phase reads them from disk instead of chat memory.
- **Confirmed decisions (`confirmed_decision`, critical):** every row of the ticket's `## Decisions` table is binding. Check plans against [`../sdlc-config/references/ticket-decisions.md`](../sdlc-config/references/ticket-decisions.md); any contradiction stops even in auto mode.
- **Decision Brief for every question:** follow [`../sdlc-config/references/decision-brief.md`](../sdlc-config/references/decision-brief.md) before asking any question.
- **Report lint before sending:** write the Phase 5 report to `$SCRATCH/sdlc-ticket-kickoff-report.md`, run `<config>/scripts/output_lint.py --kind report` and `<config>/scripts/design_check.py report`, fix every `ERROR`, and send that exact linted report verbatim (with `proposal.md`, `design.md`, `tasks.md` links, `## Decisions` table, and `**Recommendation:** <option> — <reason>`).
- **PR body lint:** in `pr` mode, lint every PR description with `output_lint.py --kind pr` and every landing title with `output_lint.py --kind commit --landing`.

## Phase 0: Resume check (always first)

1. Run `openspec list --json` and look for an active change starting with `<id>-` (case-insensitive).
2. If found, run `git branch --list "*<ID>*" "*<id>*"` and `openspec instructions apply --change "<change>" --json`; switch to the ticket branch (warn first if tree is dirty).
3. Route by state:

| State found | Next step |
| :--- | :--- |
| No active change | Phases 1–4 (`references/analyze-and-plan.md`) |
| Active change, `0/N` tasks, user says Proceed/Approve | Phase 1 (ticket only) + Phase 2 -> Phase 5.5 (`references/implement-and-close.md`) |
| Active change, `0/N` tasks, no approval | Read files -> Phase 5 (`references/kickoff-report.md`); offer Phase 3 re-check if `<BASE>` moved |
| Active change, some tasks done | Phase 5.5 (`references/implement-and-close.md`) |
| Active change, all tasks done | Phase 6 (`references/implement-and-close.md`) |

If a change was found, print a compact `### Phase 0 — Resume` table (`Change`, `Branch`, `Plan commit`, `Tasks`, `State`, `Next step`).

## Phase routing (load on entry)

| Phase | Trigger | Reference to read |
| :--- | :--- | :--- |
| **Phases 1–4** (Fetch, Branch, Align, Grill, Plan) | New ticket or Refine/Clarify | **MUST read** [`references/analyze-and-plan.md`](references/analyze-and-plan.md) before Phase 1 |
| **Phase 5** (Kickoff report & STOP) | Plan committed and validated | **MUST read** [`references/kickoff-report.md`](references/kickoff-report.md) before writing the report |
| **Phases 5.5–6** (Implement, Verify, Close-out / Land) | User answered **Proceed**, resume in progress, or `"close the session"` / `"close it"` / `"the work is finished"` | **MUST read** [`references/implement-and-close.md`](references/implement-and-close.md) before Phase 5.5 |

## Gates summary

- `research` (Phase 1): [`../sdlc-config/references/research-gate.md`](../sdlc-config/references/research-gate.md) (skipped on Phase 0 resume).
- `decision` (Phase 3.5): run [`sdlc-grill`](../sdlc-grill/SKILL.md) only when open decisions remain.
- `design.blast_radius` (Phase 5): run blast radius analysis before `plan.approve` when triggered in auto mode, or when user picks option 4.
- `plan.approve` (Phase 5 STOP): always stops after `openspec-propose` and before `openspec-apply-change` (including in auto mode) with a model-switch warning; never edit application code before explicit **Proceed**.
- `manual_test` & `land` (Phase 6): offer manual test or landing; in `pr` mode ask **ready for review or draft** in manual mode or on `autonomy.gates.land: ask` (in auto mode, reuse the existing recommendation unless no clear recommendation exists).
