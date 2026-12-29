# SDLC Grill — Checklist & Decision Record Template

## 1. Grill checklist (12 branches)

Keep only branches relevant to the subject; mark others `N/A` with a one-line reason. Order by dependency:
1. **Outcome & scope:** visible outcome for `{{project.roles}}`, explicit Out of Scope, single ticket vs epic (use `sdlc-ticket-audit` only when sizing existing tickets).
2. **Actors & permissions:** which roles act, restrictions, where enforced today (`file:line`) and for this change.
3. **Data, rules & state:** data/rules/state transitions, `{{rules.data_model}}`, effect on existing records/sessions.
4. **Project invariants:** every touched rule in `{{rules.invariants}}` and how it stays true.
5. **Contracts & sync:** API/message/schema changes; name both sides of every touched `{{rules.paired_files}}` group.
6. **UI, layout & platforms** (when `{{ui.enabled}}`): `{{ui.screens}}`, `{{ui.breakpoints}}`, `{{ui.platforms}}`, `{{rules.ui}}`, `{{ui.style_rules}}`.
7. **Assets & media:** new images/icons/files, paths, loading.
8. **Copy & i18n** (when `{{i18n.enabled}}`): `{{i18n.rule}}`, new keys, `{{i18n.locales}}`.
9. **Failure modes:** invalid input, races, timeouts, disconnects, empty/full states, user-visible behavior.
10. **Rollout & compatibility:** deploy order, migrations, config/`.env.example`, running sessions/existing data.
11. **Verifiability:** `{{commands.test}}`, manual tests, OpenSpec WHEN/THEN scenarios.
12. **Project branches:** each entry in `{{rules.grill_branches}}`.

## 2. Decision Record template (Phase 4)

Write in `{{project.artifact_language}}`. For this chat report, omit optional analysis sections that do not apply instead of using `N/A`; keep `TL;DR`, `## Decisions`, and the final `Next step` line.

````markdown
# Decision Record: <Subject>

> **TL;DR** — DONE: <what happened, one sentence>. **You need to:** <one action, or "nothing">.

## Summary
<2-3 sentences: the hardened idea and its boundaries.>

## Confirmed Decisions
| # | Branch | Decision | Evidence / Rationale |
| :--- | :--- | :--- | :--- |

## Accepted Defaults
| # | Branch | Default | Why it fits |
| :--- | :--- | :--- | :--- |

## Deferred Questions
| # | Branch | Question | Reason deferred | Answer before |
| :--- | :--- | :--- | :--- | :--- |

## Out of Scope
- <item>

## Risks
- <risk and mitigation>

## Proposed Ticket Shape
- **Type:** Task / Bug / Epic with subtasks
- **Specs affected:** <capability paths, or skip_specs: true>
- **Definition of Done (draft):**
  - <criterion>

## Decisions
N/A — the decisions are in Confirmed Decisions, Accepted Defaults, and Deferred Questions above.

**Next step:** <hand-off from Phase 5, e.g. "create the ticket with `sdlc-ticket-create`">.
````
