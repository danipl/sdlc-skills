# Worked example — a PR body for human reviewers

This is the body of PR #28 (SK-22), rewritten with the default PR body of
[`integration.md`](integration.md) ("PR body"). The first version listed edited files, the OpenSpec
archive path, and a gate table. It did not name the two effects a reviewer most needed to know:
every skill run now loads one more file, and report linting became stricter.

The body between the lines below passes `output_lint.py --kind pr`.

---

## Why
After an auto-mode run, a user could not tell which decisions they made, which the agent made, and
which are still open. No skill said which part of the work (Define, Execute, Evaluate) it serves.

## What changes
- Every report ends with a Decisions table (Decision, Made by, Where); before, decisions were spread over the report or missing.
- Every skill names its part and the gates it guards in one line under its title.
- The agent follows one short principles file, loaded at the start of every skill run.

## Non-functional impact
- Token cost: every skill run loads `principles.md` (31 lines) through Step 0.
- Compatibility: `output_lint.py --kind report` now fails a report with no Decisions section. A project with its own report templates must add the section after it upgrades.
- CI time: none measurable (4 new unit tests).

## Risks and how to review
1. `skills/sdlc-config/scripts/output_lint.py` `check_decisions`: the rule that can break existing projects.
2. `skills/sdlc-config/references/principles.md`: the rules every run now follows.

## How it was tested
CI on the PR. Also checked by hand: a sample kickoff report with a Decisions table passes `--kind report`.

Ticket: [SK-22](https://github.com/danipl/sdlc-skills/issues/22) · OpenSpec: `openspec/changes/archive/2026-12-19-sk-22-principles-part-lines/`
