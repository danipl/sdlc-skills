# `sdlc-grill`

Read-only interrogation of an idea, feature, plan, ticket, or design across a 12-branch decision tree, one question at a time, producing a Decision Record.

| Field | Value |
| :--- | :--- |
| **Part** | Define |
| **Guards** | `decision` |
| **Triggers** | `grill me`, `grill this`, `stress-test`, `challenge this plan`, `poke holes`, `what am I missing`, `machácame`, `cuestiona esto`, `ponlo a prueba`, `/sdlc-grill` |
| **Source** | [`SKILL.md`](../../skills/sdlc-grill/SKILL.md) · [`checklist-and-record.md`](../../skills/sdlc-grill/references/checklist-and-record.md) |

## Goals delivered

```text
Goals delivered by sdlc-grill:
- Ground the subject against existing tickets, ADRs, living OpenSpec specs, active changes, project rules, and touched code before asking questions.
- Walk a dependency-ordered 12-branch decision tree (scope -> actors/permissions -> data/rules/state -> invariants -> contracts/sync -> UI/layout -> assets -> copy/i18n -> failure modes -> rollout -> verifiability -> project branches).
- Ask one grounded Decision Brief question at a time, pushing back on vague answers until every branch is Confirmed, Default, Deferred (with reason + deadline), or N/A.
- Stay strictly read-only: never edit files, write specs, run openspec new change, or modify tickets.
- Emit a structured Decision Record ready to feed into sdlc-ticket-create (## Decisions / ## Open Questions), sdlc-ticket-kickoff Phase 4, or openspec-update-change.
```

## Structured output

### Decision Record template (Phase 4)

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

### Phase 2 status table (during grill loop)

```markdown
| # | Branch | Status | Decision / Note |
| :--- | :--- | :--- | :--- |
| 1 | Outcome & scope | Confirmed / Default / Deferred / N/A / Open | <note> |
```

## Workflow & gates

1. **Ground the subject:** read ticket/ADRs, `openspec/config.yaml`, `.agents/sdlc.yaml`, living specs, active changes, and touched code. Open with a 5-line max grounding summary.
2. **Build decision tree:** show the 12-branch status table ordered by dependency.
3. **Grill loop:** ask the first `Open` branch with settled dependencies using a Decision Brief; reopen downstream branches if upstream decisions shift.
4. **Decision Record:** emit the template above and lint with `output_lint.py --kind report`.
5. **Hand-off (ask first):** offer `sdlc-ticket-create`, return to `sdlc-ticket-kickoff` Phase 4, or offer `openspec-update-change` if an active change overlaps.
- **Auto mode:** non-critical branches become `Default (auto)`; critical branches still stop (`decision`).
