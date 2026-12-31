# Design: SK-103 Rich Issue and PR Descriptions

## Context

`skills/sdlc-config/scripts/output_lint.py` validates reports, artifacts, commits, steps, and PR bodies. Currently `--kind pr` checks 5 headings (`Summary`, `Why`, `How`, `Design analysis`, `Non-functional impact`) without requiring `How to review & test` or structured design evidence, and no `--kind ticket` exists. `sdlc-ticket-create` templates only basic sections, and `integration-pr.md` / `waves-and-reports.md` do not instruct agents to pull diagrams, interface diffs, invariants, decisions, and blast radius from `design.md`.

## Decisions

- **Ticket decision 1:** Expand `sdlc-ticket-create` template with `## Functional & Non-Functional Requirements`, `## Technical Context` (invariants, paired files, interfaces, Mermaid diagram, or `N/A — <reason>` for trivial changes), and `## Decisions` (from grill, research, or discussion), enforced by `output_lint.py --kind ticket`.
- **Ticket decision 2:** Keep SK-50's 6-section PR layout (`Summary`, `Why`, `How`, `Design analysis`, `Non-functional impact`, `How to review & test`), instruct single-ticket and epic `single_pr` flows to pull diagrams, interface diffs, invariants, decisions, and blast radius from `design.md` and the ticket, tighten `--kind pr`, and sync `openspec/specs/pr-description/spec.md`.
- **Agent (auto) — structured evidence check in `--kind pr`:** Accept any non-`N/A —` `Design analysis` body that contains at least one fenced block (` ``` ` / `~~~`), a Markdown table (`| ... |`), or an explicit `invariants`/`decisions`/`interface`/`diagram` bullet or label so valid designs in any style pass while one-line placeholders fail.

## Layer Changes

- **SKILL:** `skills/sdlc-ticket-create/SKILL.md`, `skills/sdlc-ticket-create/references/templates-and-reports.md`, `skills/sdlc-config/references/integration-pr.md`, `skills/sdlc-config/references/pr-body-example.md`, `skills/sdlc-epic-delivery/references/waves-and-reports.md`.
- **SCRIPT:** `skills/sdlc-config/scripts/output_lint.py`.
- **TEST:** `test/python/test_output_lint.py`.
- **DOCS:** `openspec/specs/pr-description/spec.md` (via archive), `openspec/specs/ticket-description/spec.md` (via archive).

## Design Review

### Code paths

```mermaid
flowchart LR
    TC["sdlc-ticket-create (skills/sdlc-ticket-create/SKILL.md)"] --> OL_T["output_lint.py --kind ticket [NEW] (skills/sdlc-config/scripts/output_lint.py)"]
    IP["integration-pr.md & waves-and-reports.md [CHANGED]"] --> OL_P["output_lint.py --kind pr [CHANGED] (skills/sdlc-config/scripts/output_lint.py)"]
    OL_T --> SEC["check_required_sections [NEW] (skills/sdlc-config/scripts/output_lint.py)"]
    OL_P --> SEC
    OL_P --> DA["check_pr_design_analysis [NEW] (skills/sdlc-config/scripts/output_lint.py)"]
    OL_T -->|missing section| FAIL["RESULT FAIL (exit 1)"]
    DA -->|thin non-N/A prose| FAIL

    classDef new fill:#d4edda,stroke:#28a745
    classDef changed fill:#fff3cd,stroke:#ffc107
    class OL_T,SEC,DA new
    class IP,OL_P changed
```

```text
1. Ticket lint (happy path): sdlc-ticket-create -> output_lint.py --kind ticket [NEW] -> check_required_sections [NEW] -> RESULT PASS
2. Ticket lint (missing section): output_lint.py --kind ticket [NEW] -> check_required_sections [NEW] -> RESULT FAIL (exit 1)
3. PR lint (happy path): integration-pr.md / waves-and-reports.md [CHANGED] -> output_lint.py --kind pr [CHANGED] -> check_required_sections [NEW] -> check_pr_design_analysis [NEW] -> RESULT PASS
4. PR lint (thin Design analysis): output_lint.py --kind pr [CHANGED] -> check_pr_design_analysis [NEW] -> RESULT FAIL (exit 1)
```

### State machines

N/A — no state machine is added or changed.

### Interfaces and implementations

| Interface | Where | Status | Implementations | Callers |
| :--- | :--- | :--- | :--- | :--- |
| `output_lint.py --kind` | `skills/sdlc-config/scripts/output_lint.py:173` | Changed | `main` (`output_lint.py`) | `sdlc-ticket-create`, `sdlc-ticket-kickoff`, `sdlc-epic-delivery`, `test_output_lint.py` |
| `check_required_sections` | `skills/sdlc-config/scripts/output_lint.py` | New | `check_required_sections` (`output_lint.py`) | `main` (`--kind pr`, `--kind ticket`) |
| `check_pr_design_analysis` | `skills/sdlc-config/scripts/output_lint.py` | New | `check_pr_design_analysis` (`output_lint.py`) | `main` (`--kind pr`) |

#### `output_lint.py --kind` (changed)
```diff
- ap.add_argument("--kind", choices=["report", "artifact", "commit", "step", "pr"], required=True)
+ ap.add_argument("--kind", choices=["report", "artifact", "commit", "step", "pr", "ticket"], required=True)
```

#### `check_required_sections` (new)
```python
def check_required_sections(lines, required, err):
    """Error when any required heading (level 2-4, outside fences) is missing or empty."""
```

#### `check_pr_design_analysis` (new)
```python
def check_pr_design_analysis(lines, err):
    """Error when non-N/A Design analysis lacks structured design evidence."""
```

### SOLID and patterns

| Rule | Result | Evidence |
| :--- | :--- | :--- |
| S | Holds | `check_required_sections` checks heading presence/non-emptiness; `check_pr_design_analysis` checks design evidence |
| O | Holds | Adding `--kind ticket` reuses `check_required_sections` with a section tuple instead of duplicating heading parsing |
| L | N/A — no inheritance hierarchy | — |
| I | Holds | Callers pass only the `--kind` flag they need; `--kind artifact` stays unchanged |
| D | N/A — single standalone stdlib CLI script | — |

**Patterns:** None.

### Reuse

| New structure | Existing candidates (how you searched) | Decision | Reason |
| :--- | :--- | :--- | :--- |
| `check_required_sections` | `check_pr_sections` (`skills/sdlc-config/scripts/output_lint.py:153`, read file) | Extend | Generalize `check_pr_sections` to accept any required heading tuple for both `pr` and `ticket` |
| `check_pr_design_analysis` | none (read `output_lint.py` in full) | New | No existing helper inspects Design analysis section body for structured evidence |

### Blast radius

| Area | Dependents | Tests | Risk | Mitigation |
| :--- | :--- | :--- | :--- | :--- |
| `output_lint.py --kind pr` | `integration-pr.md`, `waves-and-reports.md`, `pr-body-example.md`, `test/python/test_output_lint.py` | `test/python/test_output_lint.py` | Medium | Task 3.1: update `test_output_lint.py` and verify `pr-body-example.md` passes |
| `sdlc-ticket-create` SKILL.md | `test/check_skills.py` (line count <= 200, links, triggers) | `test/check_skills.py` | Low | Task 4.1: run `check_skills.py` and template lint |

**Outside this repository:** Downstream repos running `output_lint.py --kind pr` will now need non-empty `How to review & test` and either `N/A — <reason>` or structured evidence in `Design analysis`; existing `N/A —` bodies remain compatible.
