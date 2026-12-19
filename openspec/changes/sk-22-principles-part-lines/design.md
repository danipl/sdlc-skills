# Design

## Context

See `proposal.md` for the reason. This plan describes the code as it will be after
[SK-21](https://github.com/danipl/sdlc-skills/issues/21) lands: `docs/VISION.md` exists with the
skill-to-part table (SK-21 `design.md`, Decision D1). Facts today:

- `output_lint.py --kind report` checks the title, the TL;DR, and the last line
  (`skills/sdlc-config/scripts/output_lint.py:160`). It does not look for any section.
- `output-standard.md` section 2 has the optional sections "Decided in auto mode" and "Critical
  decisions asked" (`skills/sdlc-config/references/output-standard.md:41`).
- `skills/sdlc-ticket-kickoff/SKILL.md` has 496 lines; `test/check_skills.py` fails above 500.
- SKILL.md files start with frontmatter, then `# <Title>`, then the Step 0 note.

## Goals / Non-Goals

**Goals:**
- Every report shows who made each decision.
- Each SKILL.md says its part and the gates it guards, so an agent reads it first.

**Non-Goals:**
- No change to gate logic or to the critical categories in `autonomy.md`.
- No `check_skills.py` check for the Part line (SK-24).

## Layers

| Layer | Change |
| :--- | :--- |
| SKILL | Part line in 13 SKILL.md files; `## Decisions` in each report template linted with `--kind report`; `principles.md` (new); `step0.md`; `output-standard.md`; kickoff "Diagram rules" moved to `references/report-diagrams.md` |
| SCRIPT | `output_lint.py`: new `check_decisions` for `--kind report` |
| CLI | None |
| TEST | `test/python/test_output_lint.py`: missing section, empty section, `N/A` line, other kinds unchanged |
| INFRA | None |
| DOCS | `README.md` "Output standard" links to `principles.md` |

Paired files: the "Skill catalog" group is touched on both sides. `skills/sdlc-config/SKILL.md` gets
its Part line, and `README.md` gets the `principles.md` link. The skill table itself does not change.

Invariants:
- Project-agnostic: `principles.md` and the Part lines name no project value.
- Approval gates: no gate is removed. The Part line names the gates; it does not change them.
- Step 0: `step0.md` loads one more file; every skill still starts with Step 0.

## File changes

| File | Change |
| :--- | :--- |
| `skills/sdlc-config/references/principles.md` | New. 5 to 8 rules for the agent, link to `docs/VISION.md` |
| `skills/sdlc-config/references/step0.md` | Section 0.2 also loads `principles.md` |
| `skills/sdlc-config/references/output-standard.md` | Section 2 skeleton gains `## Decisions`; section 9 checklist names it |
| `skills/sdlc-config/scripts/output_lint.py` | New function `check_decisions`, called for `--kind report` |
| `test/python/test_output_lint.py` | 4 new tests; the `REPORT` sample gains a Decisions section |
| `skills/*/SKILL.md` (13) | Part line under the title; `## Decisions` in report templates |
| `skills/sdlc-ticket-kickoff/references/report-diagrams.md` | New. The "Diagram rules (section 1)" block, moved from `SKILL.md:384` |
| `README.md` | Link to `principles.md` in "Output standard" |

## Design Review

### Code paths

```mermaid
flowchart LR
    A["final report file (skill writes it to SCRATCH)"] --> B["main (skills/sdlc-config/scripts/output_lint.py)"]
    B --> C["report checks: title, TL;DR, last line (skills/sdlc-config/scripts/output_lint.py)"]
    C --> D["check_decisions (skills/sdlc-config/scripts/output_lint.py)"]
    D -->|missing or empty| E["ERROR line, RESULT FAIL, exit 1"]
    D -->|table or N/A line| F["RESULT PASS"]
    G["Step 0 section 0.2 (skills/sdlc-config/references/step0.md)"] --> H["principles.md (skills/sdlc-config/references/principles.md)"]
    class D,H new
    class B,G changed
    classDef new fill:#dafbe1,stroke:#1a7f37
    classDef changed fill:#fff8c5,stroke:#9a6700
```

```text
1. Report passes: main [CHANGED] → report checks → check_decisions [NEW] → RESULT PASS
2. Report without decisions: main [CHANGED] → check_decisions [NEW] → ERROR "missing '## Decisions' section" → RESULT FAIL
3. Skill start: Step 0 section 0.2 [CHANGED] → principles.md [NEW]
```

### State machines

N/A — no state machine is added or changed.

### Interfaces and implementations

| Interface | Where | Status | Implementations | Callers |
| :--- | :--- | :--- | :--- | :--- |
| `output_lint.py --kind report` | `skills/sdlc-config/scripts/output_lint.py:160` | Changed | `main` (changed) | 13 skills, through `output-standard.md` section 9 |
| `check_decisions` | `skills/sdlc-config/scripts/output_lint.py` | New | `check_decisions` (new) | `main` |

#### `output_lint.py --kind report` (changed)
```diff
     if args.kind == "report":
         content = [(n, l) for n, l in enumerate(lines, 1) if l.strip()]
         ...
+        check_decisions(lines, err)
```

#### `check_decisions` (new)
```python
def check_decisions(lines, err):
    """Report kind only. Error when '## Decisions' is missing, or when its section has
    neither a table with a 'Made by' column nor a line starting with 'N/A —'."""
```

The command line and its arguments stay the same. The check is stricter: a report without the
section now fails. Every caller is a skill in this repository, and this change updates their report
templates in the same commit. So no caller outside this change breaks.

### SOLID and patterns

| Rule | Result | Evidence |
| :--- | :--- | :--- |
| S | Holds | `check_decisions` checks one section; `main` keeps argument parsing and printing |
| O | Holds | The new check is a new function; the existing report checks do not change |
| L | N/A — no new implementation of an existing interface | — |
| I | N/A — no interface with several members is added | — |
| D | N/A — the script has no dependency to invert | — |

**Patterns:** None

### Reuse

| New structure | Existing candidates (how you searched) | Decision | Reason |
| :--- | :--- | :--- | :--- |
| `check_decisions` | report checks inline in `main` (read `output_lint.py:160`) | New | The inline checks test single lines; this one reads a whole section, so a function keeps `main` short |
| `principles.md` | `autonomy.md`, `output-standard.md` (read both) | New | Those files hold mechanics; the principles are the reasons and must be one short file that Step 0 loads |
| `references/report-diagrams.md` | none (`ls skills/sdlc-ticket-kickoff/`: no `references/` folder) | New | Moves an existing block; follows the `references/` layout of other skills |

### Blast radius

Not run — recommended: `output_lint.py` is shared code that every skill calls, and the change touches the "Skill catalog" paired files.

## Decisions

- **D1. The check looks for the section, not its position.** The skeleton says where `## Decisions`
  goes (before the last line). The linter checks only that it exists and is not empty, because some
  report templates end with a decision block (kickoff "Awaiting Your Approval").
- **D2. Keep the auto-mode tables.** "Decided in auto mode" and "Critical decisions asked" stay as they
  are, because `autonomy.md` and the gate logic are out of scope. The new table summarizes all
  decisions; auto-mode rows say `Agent (auto)`.
- **D3. Templates that get the section.** Every report template that a skill lints with `--kind
  report`. Step messages and artifacts do not get it.
- **D4. Part line position and form.** Right after the `# <Title>` line: `Part: Define, Execute · Guards:
  \`plan.approve\`, …`. Parts and gates come from `docs/VISION.md` (SK-21 Decision D1).
- **D5. Kickoff line budget.** The "Diagram rules (section 1)" block (22 lines) moves to
  `skills/sdlc-ticket-kickoff/references/report-diagrams.md`, and `SKILL.md` links to it.

- **D6. Triage report left as is.** `sdlc-pr-triage` renders `triage.md` from `triage.json` with a
  script, and the skill sends it without the report lint. Adding a Decisions section there changes
  the triage scripts, which is out of this ticket. Follow-up: add it in a later ticket.
- **D7. The Part line links to `principles.md`, not to `docs/VISION.md`.** Installed skill copies live
  in another repository, where `docs/VISION.md` does not exist. `principles.md` ships with the skills
  and links to the vision by its full URL.

## Risks / Trade-offs

- [Every report now needs the section] A skill template that misses it makes its report fail the lint
  at run time. → Task 1.3 greps every SKILL.md for `--kind report` and checks each template.
- [Line budget] Kickoff could pass 500 lines again. → Task 1.5 checks `wc -l`.
