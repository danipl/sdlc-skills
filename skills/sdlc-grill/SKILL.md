---
name: "sdlc-grill"
description: "Stress-test an idea, feature, plan, ticket, or design before creating a ticket or OpenSpec change ('grill me', 'grill this', 'stress-test', 'challenge this plan', 'what am I missing', 'machácame', '/sdlc-grill'). Read-only interrogation across a fixed decision tree one question at a time with grounded recommendations, emitting a Decision Record that hands off to sdlc-ticket-create or sdlc-ticket-kickoff. Not for brainstorming (openspec-explore) or auditing tickets (sdlc-ticket-audit)."
user-invocable: true
triggers:
  - "grill me"
  - "grill this"
  - "stress-test this"
  - "challenge this plan"
  - "poke holes"
  - "what am I missing"
  - "machácame"
  - "cuestiona esto"
  - "ponlo a prueba"
  - "/sdlc-grill"
metadata:
  stage: "Stage 0: Idea grilling (before sdlc-ticket-create, or inside sdlc-ticket-kickoff)"
  language_policy: "Converse in the user's language; Decision Record in project.artifact_language"
---

# SDLC Grill

Part: Define · Guards: `decision` · [Principles](../sdlc-config/references/principles.md)

## Step 0 (mandatory, before anything else)

Follow [`../sdlc-config/references/step0.md`](../sdlc-config/references/step0.md):
1. Run `python3 -I <config>/scripts/sdlc_config.py ready --skill sdlc-grill`. If `NOT_READY`, stop and hand off to `sdlc-config`.
2. Load only files listed in `LOAD:` lines from `ready`.
3. Follow [`../sdlc-config/references/output-standard.md`](../sdlc-config/references/output-standard.md).

Read-only interrogation of an idea, plan, or ticket until every branch is confirmed or explicitly deferred, producing a **Decision Record** that hands off to sdlc-ticket-create or back to `sdlc-ticket-kickoff`. (Route open-ended brainstorming to `openspec-explore` when installed, else `openspec.md` read-only CLI steps; use `sdlc-grill` to harden decisions.)

## Invariants

- **Read-only:** never edit files, write specs, run `openspec new change`, or modify tickets.
- **Evidence before questions:** check code, living specs, `openspec/config.yaml`, `.agents/sdlc.yaml`, and tickets first; ask only what only the user can decide. Write `not checked` for unread facts.
- **One question at a time:** every question follows [`../sdlc-config/references/decision-brief.md`](../sdlc-config/references/decision-brief.md) (send brief in chat before any question dialog). Batch only if user asks.
- **No premature finish:** end only when every branch is `Confirmed`, `Default`, `Deferred`, or `N/A`. Push back on vague answers ("sounds good").
- **Auto mode:** with auto mode on (direct call, or called from `sdlc-ticket-kickoff` or `sdlc-epic-delivery`), mark non-critical branches `Default (auto)` and ask only critical branches (gate `decision`).

## Phase routing (load on entry)

1. **Phase 1 — Ground the subject:** read ticket/comments/ADRs (if ticket), `openspec/config.yaml`, `.agents/sdlc.yaml` (`rules`, `ui`, `i18n`), touched living specs (`openspec list --specs`, `openspec show`), active changes (`openspec list --json` — if one overlaps, grill against it and hand off to `openspec-update-change`), and touched code (`{{layers}}`). Open with a 5-line max grounding summary.
2. **Phase 2 — Build decision tree:** **MUST read** [`references/checklist-and-record.md`](references/checklist-and-record.md) section 1 for the 12-branch checklist. Show the status table (`# | Branch | Status | Decision / Note`) ordered by dependency (scope -> data/rules -> contracts -> UI).
3. **Phase 3 — Grill loop:** ask the first `Open` branch with settled dependencies via a short Decision Brief. Update statuses (`Confirmed`, `Default`, `Deferred` with reason + deadline, `N/A`); reopen downstream branches if an upstream decision changes or contradicts a spec.
4. **Phase 4 — Decision Record:** **MUST read** [`references/checklist-and-record.md`](references/checklist-and-record.md) section 2 and emit the exact Decision Record schema (lint with `output_lint.py --kind report`).
5. **Phase 5 — Hand-off (ask first, never silently):** end with `**Recommendation:** <target> — <reason>`:
   - No ticket yet -> offer `sdlc-ticket-create` (Confirmed/Defaults -> `## Decisions` via [`../sdlc-config/references/ticket-decisions.md`](../sdlc-config/references/ticket-decisions.md), Deferred -> `## Open Questions`). After creation, tickets stay in backlog until a new `sdlc-ticket-kickoff` or `sdlc-epic-delivery` session starts.
   - Called from `sdlc-ticket-kickoff` -> return to kickoff Phase 4.
   - Overlapping OpenSpec change exists -> offer `openspec-update-change`.
