# Design

## Context

`integration.md` "Publish" step 3 is the only place that defines the default PR body. Kickoff
(`skills/sdlc-ticket-kickoff/SKILL.md` Phase 6 step 4) and epic delivery
(`skills/sdlc-epic-delivery/SKILL.md` Phase 4 step 5) follow it and call code host `pr-create` with
`$SCRATCH/pr-body.md`. `output_lint.py` has four kinds; only `report` checks sections
(`check_decisions`). The kickoff `SKILL.md` has 494 of its 500 allowed lines.

## Goals / Non-Goals

**Goals:** a default body that a reviewer can act on; a lint kind that stops a body without the three
key sections; a worked example.

**Non-Goals:** the epic PR body (SK-38 reuses this format); the review comment format.

## Design Review

### Code paths

```mermaid
flowchart LR
  K["Kickoff Phase 6 step 4 (skills/sdlc-ticket-kickoff/SKILL.md)"]:::changed --> P["Publish step 3 (skills/sdlc-config/references/integration.md)"]:::changed
  E["Epic Phase 4 step 5 (skills/sdlc-epic-delivery/SKILL.md)"]:::changed --> P
  P --> L["output_lint.py --kind pr (skills/sdlc-config/scripts/output_lint.py)"]:::new
  L --> C["check_pr_sections (skills/sdlc-config/scripts/output_lint.py)"]:::new
  L -->|"RESULT PASS"| G["code host pr-create (skills/sdlc-config/references/code-host.md)"]
  L -->|"RESULT FAIL"| P
  classDef new fill:#d4f7d4
  classDef changed fill:#fff3c4
```

```text
1. Create PR (happy path): kickoff or epic [CHANGED] → Publish step 3 [CHANGED] → output_lint.py --kind pr [NEW] → pr-create
2. Body misses a section: output_lint.py --kind pr [NEW] → ERROR, RESULT FAIL → the skill fixes the body → lint again
```

### State machines

N/A — no state machine is added or changed.

### Interfaces and implementations

| Interface | Where | Status | Implementations | Callers |
| :--- | :--- | :--- | :--- | :--- |
| `output_lint.py --kind` | `skills/sdlc-config/scripts/output_lint.py:122` | Changed | `main` (changed), `check_pr_sections` (new) | 15 files: every `SKILL.md` that lints, `checks.yml`, 2 test files |

#### `output_lint.py --kind` (changed)
```diff
-    ap.add_argument("--kind", choices=["report", "artifact", "commit", "step"], required=True)
+    ap.add_argument("--kind", choices=["report", "artifact", "commit", "step", "pr"], required=True)
```

The change only adds a value. Every existing call keeps its result, so it stays compatible.

### SOLID and patterns

| Rule | Result | Evidence |
| :--- | :--- | :--- |
| S | Holds | `check_pr_sections` only checks PR sections; the word checks stay in `main` |
| O | Holds | The new kind is one more branch next to `report`, `commit`, `step`, the existing layout |
| L | N/A — no new implementation of an existing interface | — |
| I | N/A — a command line script, no interface with members | — |
| D | N/A — no infrastructure dependency | — |

**Patterns:** None

### Reuse

| New structure | Existing candidates (how you searched) | Decision | Reason |
| :--- | :--- | :--- | :--- |
| `check_pr_sections` | `check_decisions` in `output_lint.py` (read the file) | New | `check_decisions` checks one fixed heading and a table; PR sections need three headings at levels 2 to 4 and only non-empty text. It follows the same shape: a function that calls `err` |
| `pr-body-example.md` | `skills/sdlc-ticket-kickoff/references/report-diagrams.md` (ls `references/`) | New | No example PR body exists; the file follows the layout of other reference files |

### Blast radius

| Area | Dependents | Tests | Risk | Mitigation |
| :--- | :--- | :--- | :--- | :--- |
| `output_lint.py --kind` | 13 `SKILL.md` files and `checks.yml:57` call `report`, `artifact`, `commit`, or `step` | `test/python/test_output_lint.py`; `test/python/test_triage.py:451` | Low | None needed: existing kinds keep their code path |
| PR body rule in `integration.md` | `sdlc-pr-review` close-out, `wild-frontend-designer` close-out (`skills/wild-frontend-designer/SKILL.md:240`) follow "Publish" | none (text) | Medium | Task 1.1 states the rule once in `integration.md`, so every skill that follows "Publish" gets it |
| Projects with a PR template | their filled bodies may lack the three headings | none (outside this repository) | Medium | Task 1.1 says to add the three headings inside the template; the proposal Impact names the upgrade effect |

**Outside this repository:** projects that use a PR template must add the Why, What changes, and Non-functional impact headings to filled bodies after they upgrade.

## Decisions

- **D1. Headings at level 2 to 4, case ignored.** A PR template often has its own level 2 sections.
  Allowing levels 3 and 4 lets the three headings sit inside them.
- **D2. Only the three key sections are required.** Risks and How it was tested can be short or
  merged into a template's own sections; the ticket names only Why, What changes, and Non-functional
  impact for the lint.
- **D3. The worked example is a separate reference file** (`pr-body-example.md`), so `integration.md`
  stays short and the example can be linted as a whole file in a test.
- **D4. Kickoff stays under 500 lines** by changing its existing `pr` landing line instead of adding
  lines.
- **D5. `--kind pr` runs the same writing checks as `artifact`** (banned words, placeholders), plus
  the section check. (auto)

## Risks / Trade-offs

- [A project template uses other names, for example "Motivation"] The lint fails. → The rule says to
  add the three headings; the error message names the missing heading.
