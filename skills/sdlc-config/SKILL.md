---
name: sdlc-config
description: "Set up or update .agents/sdlc.yaml for the sdlc-* skills (tracker, code host, branch/commit rules, integration mode, OpenSpec, layers, commands, rules, UI, i18n, triage, manual-test, release) and run sdlc doctor to check required tools and auth. Use for 'set up sdlc', 'configure sdlc', 'init sdlc config', 'sdlc doctor', '/sdlc-config', or when another skill hits NOT_READY. Also holds the shared references and scripts."
user-invocable: true
---

# SDLC Config — Project Setup & Doctor

Part: Define · Guards: `config.write` · [Principles](../sdlc-config/references/principles.md)

> **Output standard (mandatory):** follow [`references/output-standard.md`](references/output-standard.md); lint reports and artifacts with `scripts/output_lint.py`.

Each repository describes itself once in `.agents/sdlc.yaml` so the `sdlc-*` skills stay project-agnostic.

## Skill family

| Skill | Job |
| :--- | :--- |
| `sdlc-grill` | Stress-test an idea or plan, one question at a time → Decision Record |
| `sdlc-ticket-create` | Create tickets / epics / subtasks with a standard structure |
| `sdlc-ticket-audit` | Check an existing ticket before work: keep / update / close, right size |
| `sdlc-ticket-kickoff` | Branch, OpenSpec change, approval, implementation, landing |
| `sdlc-epic-delivery` | A whole epic: orchestrator delegates investigation and implementation to fresh child sessions, publishes once |
| `sdlc-manual-test` | Guided hands-on test of a branch before landing |
| `sdlc-pr-review` | Strict review of a branch or PR, verdict, close-out |
| `sdlc-pr-triage` | After review and CI: can the PR merge without a human, or what must a human check |
| `sdlc-pr-feedback` | Evaluate review comments, update the plan, fix |
| `sdlc-release` | Semver bump, changelog, tag, GitHub release |
| `wild-frontend-designer` | Live screen-by-screen UI polish session, ending in one ticket |

## Shared references & scripts (`../sdlc-config/`)

- **References:** `references/step0.md`, `references/sdlc.template.yaml`, `references/principles.md`, `references/output-standard.md`, `references/tracker-contract.md`, `references/tracker-{github,gitlab,jira,linear,youtrack,custom}.md`, `references/code-host.md`, `references/integration.md`, `references/integration-{pr,direct}.md`, `references/decision-brief.md`, `references/design-review.md`, `references/autonomy.md`, `references/research-gate.md`, `references/openspec.md`, `references/ticket-decisions.md`, `references/pr-body-example.md`, `examples/*.yaml`.
- **Scripts:** `scripts/sdlc_config.py` (`path`, `check`, `get`, `ready --skill <name>`), `scripts/doctor.py`, `scripts/output_lint.py`, `scripts/design_check.py`.

## Invariants

- **Gate `config.write` (always asks, even in auto mode):** never write `.agents/sdlc.yaml` or `AGENTS.md` before explicit user approval.
- **Tracker confirmation:** collect evidence first, then always ask the user to confirm the tracker.
- **Installs & auth (`foreign_work`):** never install tools without explicit yes (one tool at a time); never handle passwords or tokens in chat or files.
- **Handoff resume:** when another skill sent the user here on `NOT_READY`, run setup (no file) or update (listed keys only), verify `sdlc_config.py ready --skill <calling skill>` prints `RESULT READY`, then resume the user's original request without asking them to repeat it.

## Workflow routing (load on entry)

| Workflow | Trigger | Reference to read |
| :--- | :--- | :--- |
| **Setup / Update** | Missing `.agents/sdlc.yaml`, `NOT_READY` handoff, or user wants to edit config | **MUST read** [`references/setup-and-doctor.md`](references/setup-and-doctor.md) sections 1–2 |
| **Doctor** | "sdlc doctor", "check my sdlc setup", end of setup, or missing/unauthenticated tool | **MUST read** [`references/setup-and-doctor.md`](references/setup-and-doctor.md) section 3 |
| **PR triage setup** | "set up PR triage", "turn on triage auto merge", or `triage.enabled` missing | **MUST read** [`references/setup-and-doctor.md`](references/setup-and-doctor.md) section 4 and [`../sdlc-pr-triage/references/triage-ci.md`](../sdlc-pr-triage/references/triage-ci.md) |
