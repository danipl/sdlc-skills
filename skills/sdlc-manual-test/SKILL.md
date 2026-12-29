---
name: "sdlc-manual-test"
description: "Guided hands-on testing of a finished branch before landing ('walk me through testing', 'manual test <ID>', 'smoke test my branch', 'prueba manual', '/sdlc-manual-test'). Scopes checks strictly to the named ticket, epic, feature, or session, prepares the local stack via env_ready.py, guides one check at a time with pre-checked expected results, runs browser DevTools checks itself, files out-of-scope follow-up tickets, fixes in-scope bugs, and summarizes. Not for code review (sdlc-pr-review)."
user-invocable: true
triggers:
  - "walk me through testing"
  - "guide me through the checks"
  - "manual test"
  - "manual verification"
  - "smoke test my branch"
  - "let me check it works"
  - "guíame para probar"
  - "prueba manual"
  - "/sdlc-manual-test"
argument-hint: "[ticket / subtask / epic id] [openspec/changes/<name>/] [<base branch or commit>] [fresh] [free-text scope]"
metadata:
  stage: "After implementation, before landing (optional step of sdlc-ticket-kickoff Phase 6)"
  language_policy: "Converse in the user's language; report file and tickets in project.artifact_language"
---

# SDLC Manual Test

Part: Evaluate · Guards: `manual_test`, `ticket.create`, `ticket.update` · [Principles](../sdlc-config/references/principles.md)

## Step 0 (mandatory, before anything else)

Follow [`../sdlc-config/references/step0.md`](../sdlc-config/references/step0.md):
1. Run `python3 -I <config>/scripts/sdlc_config.py ready --skill sdlc-manual-test`. If `NOT_READY`, stop and hand off to `sdlc-config`.
2. Load only files listed in `LOAD:` lines from `ready`.
3. Follow [`../sdlc-config/references/output-standard.md`](../sdlc-config/references/output-standard.md) (Phase 3 uses short step messages without TL;DR; Phase 7 uses the full report skeleton).

`$S` = this skill's `scripts/` folder. `$M` = `$(git rev-parse --absolute-git-dir)/manual-checks/`.

## Invariants

- **The developer decides:** never mark a check passed on the developer's behalf. The agent runs `env_ready.py`, seeds data, and runs browser DevTools checks; the developer performs the test steps and replies.
- **No code changes during Phase 3:** fixes happen only in Phase 6 after Phase 4 sorts every item.
- **Proactive without overstepping:** pick checks, run `env_ready.py`, assign bug severity, file out-of-scope medium/big tickets (Phase 5), and fix in-scope bugs (Phase 6) without asking. Ask only for off-topic quick wins (`ticket.create`), ticket comments (`ticket.update`, except in auto mode where the final yes/no recommendation applies), and stopping foreign processes (`foreign_work`). Never push, open a PR, or merge here.
- **Every command returns control:** never run `tail -f`, foreground servers, interactive shells, or `{{manual_test.forbidden_commands}}`.
- **Plain-text loop, no dialogs:** one check per message, full copy-ready URLs (plain text, not code blocks), save progress to the report file after every answer.

## Phase 0–1: Preflight & scoped checks

1. Note start time (`date '+%H:%M:%S'`). Start stack in background:
   ```bash
   python3 -I <S>/env_ready.py [--ticket <ID>] [--fresh] > "$(git rev-parse --absolute-git-dir)/manual-checks/env-ready.out" 2>&1
   ```
   Tell the developer you are preparing the local stack in the background.
2. Resolve base (`{{repo.remote}}/{{repo.default_branch}}` if not given, `git fetch`), `git status --short`, change dir (`openspec/changes/<id>-*`), and report path (`openspec/changes/<change>/manual-checks-<key>.md` or `$M/<key>.md`). If report exists, ask resume vs restart (**Recommendation:** resume).
3. **Pick strict scope:** ticket/subtask -> only commits/DoD/OpenSpec for `<ID>`; epic -> its subtasks; named feature -> only that feature; nothing -> only this session's edits. Print `Scope: <one line>`.
4. **Build checks:** read only the scope diff; write 1 check per changed observable behavior (linked to DoD/scenario/task). Skip unchanged areas and non-observable refactors/docs (run verification gate in background instead). Print the numbered list (do not ask confirmation), write to report, and enter Phase 2.

## Phase 2–7 routing (load on entry)

| Phase | Trigger | Reference to read |
| :--- | :--- | :--- |
| **Phase 2–3** (Env card + check loop) | Checks listed | **MUST read** [`references/test-loop-and-report.md`](references/test-loop-and-report.md) sections 1–2 |
| **Phase 4–6** (Gate, follow-up tickets, in-session fixes) | Last check answered | **MUST read** [`references/test-loop-and-report.md`](references/test-loop-and-report.md) section 3 |
| **Phase 7** (Final summary + stack stop via `stack_stop.py`) | Ready for summary | **MUST read** [`references/test-loop-and-report.md`](references/test-loop-and-report.md) section 4 |
