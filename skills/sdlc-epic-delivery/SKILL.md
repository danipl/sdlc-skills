---
name: sdlc-epic-delivery
description: "Deliver a whole epic end to end ('deliver epic <ID>', 'implement the whole epic', 'haz la épica <ID> entera', '/sdlc-epic-delivery <ID>'). Runs Phase 0 resume, analyzes open subtasks, resolves all critical questions and ready vs draft upfront in Phase 2, proposes OpenSpec changes in waves, then builds and verifies all waves before publishing once (single_pr, stacked_prs, or direct). Not for single tickets (sdlc-ticket-kickoff) or auditing (sdlc-ticket-audit)."
user-invocable: true
triggers:
  - "deliver epic"
  - "implement the epic"
  - "whole epic"
  - "remaining tickets of"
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

`<BASE>` = `{{repo.remote}}/{{repo.default_branch}}`. Topology in `pr` mode comes from `{{repo.epic_delivery}}` (`single_pr` default, or `stacked_prs`). Reuses [`sdlc-ticket-kickoff`](../sdlc-ticket-kickoff/SKILL.md) per subtask: analyze all open subtasks -> resolve all critical questions and `ready vs draft` once in Phase 2 -> propose all OpenSpec changes + waves -> after acceptance, build and verify every wave locally, then publish once.

## Invariants & stop rules

- **Mandatory stops (end turn & wait):** stop at (1) **Phase 2** (`decision` gate) whenever any critical question, ambiguity, or (in `pr` mode, when manual mode or `autonomy.gates.land: ask` applies and it is unresolved) **ready for review or draft** is open — never create branches, OpenSpec changes, or code until answered; and (2) **Phase 3** (`plan.approve` gate) — always stops after proposing OpenSpec changes (`openspec-propose`) and before implementation (`openspec-apply-change`), in both manual and auto mode, with a model-switch warning; never edit application code or enter Phase 4 until the user explicitly replies **Accept**. In `pr` mode with auto mode enabled and no `ask` override, reuse the existing `ready vs draft` recommendation in Phase 2 unless no clear recommendation exists (`no_clear_recommendation`); never ask it mid-Phase 4.
- **Build all before publishing:** build and verify every wave locally before opening any PR or pushing `{{repo.default_branch}}`. In `pr` mode, publish all PRs at once without auto-merging, using the same flow for ready and draft (only `--draft` differs). In `direct` mode, squash-commit all subtasks and push `{{repo.default_branch}}` once at the end.
- **Failure holdback:** if any subtask fails verification after 3 fix rounds or hits an unforeseen critical decision mid-Phase 4, hold all publishing. Open no PRs, do not push `{{repo.default_branch}}`, keep local commits for Phase 0 resume, and report. If the code host refuses `--draft`, stop and ask whether to create ready PRs or stop.
- **Every subtask gets an OpenSpec change:** written, validated, implemented, and archived under `openspec/changes/archive/` on its branch before publishing. Lint every PR body with `output_lint.py --kind pr` and every landing title with `output_lint.py --kind commit --landing`.
- **Single publisher:** parallel workers never push; this session integrates branches and publishes. Never force-push. Never leak secrets.

## Phase 0: Resume (always first)

Run `git fetch {{repo.remote}} {{repo.default_branch}}`, `git status`, `openspec list --json`, and check both the epic (`<EPIC-ID>`) and every subtask (`<ID>`) via `git log <BASE> --oneline --grep "<ID>"`, `git branch --list "*<id>-*" "*<ID>-*"`, and (in `pr` mode) code host `pr-list <ID>` / `pr-list <EPIC-ID>`:

| Found (`single_pr` or `stacked_prs`) | State | Next step |
| :--- | :--- | :--- |
| Subtask commit on `<BASE>` or merged PR | Done | Skip subtask; if ticket still open, tracker `close-done` |
| Open PR (ready or draft) for epic (`single_pr`) or subtask (`stacked_prs`) | In review | Skip publishing that PR; report open PRs in Phase 5 |
| Local epic branch (`single_pr`) or all subtask branches (`stacked_prs`) verified, unpushed | Built locally | Resume Phase 4 publish step (`references/waves-and-reports.md` section 3) |
| Local epic or subtask branch with partial implementation commits | Applying / Held | Continue Phase 4 from first incomplete wave or unticked task |
| Local epic or subtask branch with only OpenSpec change commits | Proposed | Phase 3 acceptance (skip if already accepted in this conversation) |
| Nothing | Open | Phase 1 |

## Phase 1–2: Analyze & clarify (all open subtasks first)

1. **Fetch:** tracker `read` epic, `children`, and epic task list; `read` every open subtask. Run [`../sdlc-config/references/research-gate.md`](../sdlc-config/references/research-gate.md) (gate `research`) once across all subtasks with a signal.
2. **Analyze:** inspect touched code, drift, living specs, project rules (`invariants`, `paired_files`), dependencies (same-file edits or explicit deps; docs after code), layer changes, and toolchain (`{{commands.toolchain}}`, `openspec --version`). Prepare the `Phase 1 — Epic Analysis` table (`Subtask | Title | State · Stage | Progress | Depends on | Needs | Questions`) to include inside your reply (after the TL;DR line, never before `# <Report type>:`).
3. **Clarify upfront (Phase 2 — STOP if any question is open):** in `pr` mode, read `{{autonomy.gates}}` first. With `land: ask` and no answer in chat, **ready for review or draft** is an open question even in auto mode: ask it now, never pick it yourself, and never leave it for the landing step. Then list every critical question (`autonomy.md` section 3), cross-subtask ambiguity, and (in `pr` mode, unless already answered in chat or resolved by auto mode's clear recommendation with no `ask` override) **ready for review or draft** across all open subtasks. If any question exists, send one report starting with `# Epic Analysis: [<EPIC-ID>] <Epic title>`, the TL;DR line, the Phase 1 table, and one [Decision Brief](../sdlc-config/references/decision-brief.md) per question, and **STOP — end your turn and wait for the user's answer before creating branches, OpenSpec changes, or code**. Only if zero questions exist (and `ready vs draft` is resolved, or `direct` mode), proceed directly to Phase 3 and emit ONLY the Phase 3 `# Epic Proposal:` report (do not prepend `Research:`, `### Phase 1`, or `Questions: none` before `# Epic Proposal:`).

## Phase 3–5 routing (load on entry)

| Phase | Trigger | Reference to read |
| :--- | :--- | :--- |
| **Phase 3** (Propose changes + waves + acceptance) | Phase 2 clear | **MUST read** [`references/waves-and-reports.md`](references/waves-and-reports.md) sections 1–2 |
| **Phase 4** (Build all waves, verify, publish once) | User accepted proposal | **MUST read** [`references/waves-and-reports.md`](references/waves-and-reports.md) section 3 |
| **Phase 5** (Epic report) | Published or held on failure | **MUST read** [`references/waves-and-reports.md`](references/waves-and-reports.md) section 4 |
