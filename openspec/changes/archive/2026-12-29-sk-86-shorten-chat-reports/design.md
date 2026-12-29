# Design

## Context

The current report instructions require fixed section order and `N/A` for unused sections
(`skills/sdlc-config/references/output-standard.md:27-78`). `design_check.py report` also requires a
Design Review heading (`skills/sdlc-config/scripts/design_check.py:372-381`). In contrast,
`output_lint.py --kind report` already checks the title, `TL;DR`, last line, and `Decisions`
(`skills/sdlc-config/scripts/output_lint.py:249-266`) without requiring optional analysis sections.

## Goals / Non-Goals

**Goals:**

- Make chat reports shorter by omitting unused optional analysis sections.
- Keep required report content and existing validation gates.
- Update focused tests and the `report-format` delta.

**Non-Goals:**

- Change ticket bodies, PR bodies, triage reports posted to PRs, or Context Brief artifacts.
- Change auto-mode gates, SK-87, AR-10/armarally, or active SK-50/SK-31 changes.

## Layer-by-layer changes

### SKILL

- Update `skills/sdlc-config/references/output-standard.md` and the chat Design Review shape in
  `skills/sdlc-config/references/design-review.md` to distinguish required content from optional
  analysis sections.
- Add a Required/Optional Design Review facts marker to the kickoff report template; missing or unknown
  markers default to required.
- Update chat report templates in kickoff, audit, ticket-create, epic-delivery, manual-test,
  pr-feedback, pr-review, release, grill, config, and wild-frontend-designer. In ticket-create, change
  only the chat report portion; leave the ticket body format unchanged.
- Leave `skills/sdlc-pr-triage/scripts/triage_gate.py` and
  `skills/sdlc-ticket-research/references/context-brief-template.md` unchanged.

### SCRIPT

- Extend `skills/sdlc-config/scripts/design_check.py` report handling so a missing Design Review
  section is accepted only when the kickoff facts row marks it Optional. A Required or unknown marker
  keeps the missing-section error. Keep checks for a present section, including required bullets and
  blast radius options.
- Keep `skills/sdlc-config/scripts/output_lint.py` required report checks unchanged. Its existing
  `TL;DR`, Decisions, and last-line checks already enforce required content.

### TEST

- Add focused cases to `test/python/test_output_lint.py` for omitted optional sections and missing
  required content.
- Add focused cases to `test/python/test_design_check.py` for Optional omission, Required or unknown
  marker failures, and existing gate failures when the section is present.
- Keep the static Step 0 and Decisions guards in `test/check_skills.py` and
  `test/python/test_check_skills.py`; no exception for omitted optional sections is needed.

### DOCS

- Keep the new requirements in this change's `specs/report-format/spec.md` delta. Archive merges them
  into the living spec; do not edit active SK-50 or SK-31 changes.
- Update the README Output standard summary during implementation. Leave `pr-description` and
  `ticket-decisions` specs unchanged.

### Paired files and invariants

- `README.md ## Skills` and `skills/sdlc-config/SKILL.md ## Skill family` stay unchanged; no paired
  catalog edit is required.
- Skills stay project-agnostic. Step 0, approval gates, and verification remain active.

## Decisions

| ID | Decision | Rationale and alternative | Ticket decision |
| :--- | :--- | :--- | :--- |
| D1 | Limit the change to chat reports. | Triage PR reports and Context Brief artifacts have different consumers; changing them would break their formats. | Ticket decision 1: chat output changes without ticket or PR body changes. |
| D2 | Use a Required/Optional Design Review facts marker; missing or unknown markers keep the missing-section error. | This preserves critical Design Review evidence while allowing optional omission. | User decision: keep critical Design Review required; ticket decision 2: verification and failure stops remain active. |
| D3 | Add a focused SK-86 delta and tests. | Active SK-50 and SK-31 changes have separate contracts; editing them would create drift and conflicts. | Ticket decision 3: reuse lint and tests with focused scenarios. |

## Risks / Trade-offs

- Omission can hide useful context → mark sections as optional and test both omitted and included cases.
- A broad design-check change can weaken gates → default missing or unknown markers to required and keep
  existing checks when the section is present.
- Many templates can drift → update them together and run the configured lint loop and tests.

## Migration Plan

No runtime migration is needed. Archive the delta to update the living `report-format` spec. Roll back
by reverting the template, script, test, and README changes together.

## Open Questions

N/A — no open architectural questions; approved decisions are recorded above.

## Design Review

### Code paths

```mermaid
flowchart LR
    A["output-standard.md report skeleton (skills/sdlc-config/references/output-standard.md) CHANGED"] --> B["chat report templates (skills) CHANGED"]
    B --> C["design_check.py report (skills/sdlc-config/scripts/design_check.py) CHANGED"]
    C --> D["output_lint.py report (skills/sdlc-config/scripts/output_lint.py) UNCHANGED"]
    D --> E["focused tests (test/python) CHANGED"]
    classDef changed fill:#f9f,stroke:#333,stroke-width:1px;
    class A,B,C,E changed;
```

```text
1. Chat report production: output-standard.md → chat report templates [CHANGED] → output_lint.py report
2. Optional Design Review omission: design_check.py report [CHANGED] → focused tests [CHANGED]
3. Required report checks: output_lint.py report → TL;DR, Decisions, and last-line errors [UNCHANGED]
```

### State machines

N/A — no state machine is added or changed.

### Interfaces and implementations

| Interface | Where | Status | Implementations | Callers |
| :--- | :--- | :--- | :--- | :--- |
| `design_check.py report` | `skills/sdlc-config/scripts/design_check.py:372` | Changed | Existing report checker (changed) | `sdlc-ticket-kickoff/SKILL.md:47`; `kickoff-report.md:7` |
| `report-format chat report contract` | `openspec/specs/report-format/spec.md` | Changed | Chat report templates (changed) | Report-producing skills |

#### `design_check.py report` (changed)

```diff
- A missing `## <n>. Design Review` heading is an error
+ A missing heading is accepted only with an Optional facts marker; Required or unknown markers keep the error
```

#### `report-format chat report contract` (changed)

```diff
- Unused optional analysis sections print `N/A`
+ Unused optional analysis sections are omitted; required content remains
```

### SOLID and patterns

| Rule | Result | Evidence |
| :--- | :--- | :--- |
| S | Holds | Report templates own output; validation scripts keep their separate checks. |
| O | Holds | Extend the existing report checker instead of adding a parallel validation path. |
| L | N/A — no new implementation of an existing interface | — |
| I | Holds | Report, artifact, commit, and PR checks remain separate. |
| D | Holds | No new interface or dependency boundary is introduced. |

**Patterns:** None — extend existing report checks and templates.

### Reuse

N/A — no new structure; existing output lint, design check, and report templates are extended.

### Blast radius

| Area | Dependents | Tests | Risk | Mitigation |
| :--- | :--- | :--- | :--- | :--- |
| `output-standard.md` chat skeleton | All report-producing skills and chat templates | `test/check_skills.py`; `test/python/test_output_lint.py` | Medium | Tasks 1.1–1.6, 3.1–3.3, and the configured lint loop |
| `design_check.py report` | `sdlc-ticket-kickoff/SKILL.md:47`; `kickoff-report.md:7`; `design-review.md:307` | `test/python/test_design_check.py` | Medium | Task 2.1 and focused report fixtures |
| `output_lint.py --kind report` | Report-producing skills and excluded triage report tests | `test/python/test_output_lint.py`; `test/python/test_triage.py` | Low | Tasks 3.1–3.3; keep triage fixtures unchanged |

**Outside this repository:** Downstream skill users see shorter chat text; no API clients, stored data,
or deploy order are affected.
