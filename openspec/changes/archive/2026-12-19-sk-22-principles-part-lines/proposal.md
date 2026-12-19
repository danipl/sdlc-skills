# Proposal

## Why

[SK-22](https://github.com/danipl/sdlc-skills/issues/22), part of epic [SK-19](https://github.com/danipl/sdlc-skills/issues/19).
No skill says which part of the vision it serves or which human decisions it guards. In auto mode,
final reports list the agent's choices (`Auto: <gate> → …`), but no report shows in one place which
decisions the user made, which the agent made, and which are still open. The user loses track of the
decisions that matter.

## What Changes

- New `skills/sdlc-config/references/principles.md`: the rules that come from the vision, written for
  the agent. The human owns Define and Evaluate; the agent never takes a critical decision on its own;
  every report shows the decisions. It links to `docs/VISION.md` for the reasons.
- One header line in each of the 13 SKILL.md files: `Part: <Define | Execute | Evaluate> · Guards: <gate ids>`.
  Skills that span two parts name both.
- `step0.md` loads `principles.md`.
- `output-standard.md`: every report has a `## Decisions` section before the last line: a table
  (Decision, Made by, Where) or `N/A — no decisions`.
- `output_lint.py --kind report` fails a report with no `## Decisions` section. New unit tests.
- Every report template linted with `--kind report` gets the `## Decisions` section.
- `sdlc-ticket-kickoff` stays under 500 lines: its "Diagram rules" block moves to
  `skills/sdlc-ticket-kickoff/references/report-diagrams.md`.
- README "Output standard" links to `principles.md`.

## Capabilities

### New Capabilities

- `report-format`: the fixed shape of every skill report, starting with the Decisions section and its lint check.

### Modified Capabilities

None.

## Impact

- Files: 13 `skills/*/SKILL.md`, `skills/sdlc-config/references/principles.md` (new),
  `step0.md`, `output-standard.md`, `skills/sdlc-config/scripts/output_lint.py`,
  `test/python/test_output_lint.py`, `skills/sdlc-ticket-kickoff/references/report-diagrams.md` (new), `README.md`.
- Every skill: its final report must now carry a `## Decisions` section, or the lint step fails.
- Builds on [SK-20](https://github.com/danipl/sdlc-skills/issues/20) and [SK-21](https://github.com/danipl/sdlc-skills/issues/21) (`docs/VISION.md` and its skill-to-part table).
- Out of scope: the `## Decisions` table in tickets (SK-23), and `check_skills.py` checks for the Part line (SK-24).
