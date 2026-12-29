---
name: sdlc-epic-delivery
description: "Deliver a whole epic end to end across all open subtasks ('deliver epic <ID>', 'implement the whole epic', 'complete the remaining tickets of <ID>', 'haz la épica <ID> entera', '/sdlc-epic-delivery <ID>'). Runs Phase 0 resume, analyzes every open subtask, clarifies important questions once, proposes all OpenSpec changes with waves for acceptance, then applies, verifies, and lands each subtask via PR or direct squash and closes tickets. Not for a single ticket (sdlc-ticket-kickoff) or auditing (sdlc-ticket-audit)."
user-invocable: true
triggers:
  - "deliver epic"
  - "implement the epic"
  - "whole epic"
  - "remaining tickets of"
  - "auto-mode"
  - "haz la épica"
  - "épica completa"
  - "/sdlc-epic-delivery"
---

# SDLC Epic Delivery (0 to 1)

Part: Define, Execute · Guards: `research`, `decision`, `plan.approve`, `land` · [Principles](../sdlc-config/references/principles.md)

## Step 0 (mandatory, before anything else)

Follow [`../sdlc-config/references/step0.md`](../sdlc-config/references/step0.md):
1. Run `python3 -I <config>/scripts/sdlc_config.py ready --skill sdlc-epic-delivery`. If `NOT_READY`, stop and hand off to `sdlc-config`.
2. Load only files listed in `LOAD:` lines from `ready`.
3. Follow [`../sdlc-config/references/output-standard.md`](../sdlc-config/references/output-standard.md).

`<BASE>` = `{{repo.remote}}/{{repo.default_branch}}`. Reuses [`sdlc-ticket-kickoff`](../sdlc-ticket-kickoff/SKILL.md) per subtask: analyze all open subtasks -> clarify once -> propose all OpenSpec changes + waves -> after acceptance, apply and land each subtask with no further stops.

## Invariants & stop rules

- **Stop only at:** Phase 2 questions (if any, gate `decision`) and Phase 3 acceptance (gate `plan.approve`). In `pr` mode, always ask **ready for review or draft** before creating PRs (never answered by auto mode; ask in Phase 2 or Phase 3, never mid-Phase 4).
- **After acceptance:** interrupt only for an unforeseen critical decision, a check failing after 3 fix rounds, a push/merge rejected for a reason other than `<BASE>` moved (e.g. `REVIEW_REQUIRED` -> stop landing dependent waves and report), or an action requiring explicit permission.
- **Every subtask gets an OpenSpec change:** written, validated, implemented, archived under `openspec/changes/archive/`, and landed. Lint every PR body with `output_lint.py --kind pr` and every landing title with `output_lint.py --kind commit --landing`.
- **Linear landing:** parallel workers never push; this session lands one subtask at a time via `integration-pr.md` or `integration-direct.md`. Never force-push. Never leak secrets.

## Phase 0: Resume (always first)

Run `git fetch {{repo.remote}} {{repo.default_branch}}`, `git status`, `openspec list --json`, and per subtask check `git log <BASE> --oneline --grep "<ID>"`, `git branch --list "*<id>-*" "*<ID>-*"`, and (in `pr` mode) code host `pr-list <ID>`:

| Found | State | Next step |
| :--- | :--- | :--- |
| Commit on `<BASE>` or merged PR | Done | Skip; if ticket still open, tracker `close-done` |
| Open **draft** PR | Waiting for user | Do not merge or start dependent waves; report waiting |
| Archived change on branch or open non-draft PR | Landing interrupted | Finish Phase 4 landing (`references/waves-and-reports.md`) |
| Local branch with implementation commits | Applying | Continue Phase 4 unticked tasks on that branch |
| Local branch with only OpenSpec change commit | Proposed | Phase 3 acceptance (skip if already accepted in this conversation) |
| Nothing | Open | Phase 1 |

## Phase 1–2: Analyze & clarify (all open subtasks first)

1. **Fetch:** tracker `read` epic, `children`, and epic task list; `read` every open subtask. Run [`../sdlc-config/references/research-gate.md`](../sdlc-config/references/research-gate.md) (gate `research`) once across all subtasks with a signal.
2. **Analyze:** inspect touched code, drift, living specs, project rules (`invariants`, `paired_files`), dependencies (same-file edits or explicit deps; docs after code), layer changes, and toolchain (`{{commands.toolchain}}`, `openspec --version`). Print `### Phase 1 — Epic Analysis` table (`Subtask | Title | State · Stage | Progress | Depends on | Needs | Questions`).
3. **Clarify (Phase 2):** if no important questions (wrong guess changes behavior, scope, rules, security, or invariants), print `Questions: none — writing the proposals` and proceed to Phase 3. Otherwise send one [Decision Brief](../sdlc-config/references/decision-brief.md) per question and ask all in one call (up to 4 per call).

## Phase 3–5 routing (load on entry)

| Phase | Trigger | Reference to read |
| :--- | :--- | :--- |
| **Phase 3** (Propose changes + waves + acceptance) | Phase 2 clear | **MUST read** [`references/waves-and-reports.md`](references/waves-and-reports.md) sections 1–2 |
| **Phase 4** (Apply waves, verify, land, stages) | User accepted proposal | **MUST read** [`references/waves-and-reports.md`](references/waves-and-reports.md) section 3 |
| **Phase 5** (Epic report) | All waves landed or stopped | **MUST read** [`references/waves-and-reports.md`](references/waves-and-reports.md) section 4 |
