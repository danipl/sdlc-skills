# Proposal

## Why

[SK-36](https://github.com/danipl/sdlc-skills/issues/36), part of epic [SK-35](https://github.com/danipl/sdlc-skills/issues/35).
When a repository has no PR template, the skills fill the PR body with Summary, OpenSpec change link,
Verification, and Manual test result. The PRs of epic #19 show the result: file lists, archive paths,
and gate tables. A reviewer cannot see why the change exists, what behaves differently, or its
non-functional impact. PR #28 made every skill load one more file and made `--kind report` reject
reports without a Decisions section; its body says neither.

## What Changes

- `integration.md` "Publish" step 3: a new default PR body with 6 parts in a fixed order: Why, What
  changes, Non-functional impact, Risks and how to review, How it was tested, and a last line with the
  ticket and OpenSpec links.
- A short writing rule next to it: describe behavior, not files; no gate tables; no workflow
  narration.
- With a PR template: fill it, and cover Why, What changes, and Non-functional impact in it, under
  headings with those names.
- `output_lint.py --kind pr`: fails a body without a non-empty Why, What changes, or Non-functional
  impact section. Kickoff and epic delivery lint `$SCRATCH/pr-body.md` with it before `pr-create`.
- New `skills/sdlc-config/references/pr-body-example.md`: PR #28 rewritten with the new body, as a
  worked example that passes `--kind pr`.
- Unit tests for `--kind pr`.

## Capabilities

### New Capabilities

- `pr-description`: the default PR body, its writing rule, and the `--kind pr` lint check.

### Modified Capabilities

None.

## Impact

- Files: `skills/sdlc-config/references/integration.md`, `skills/sdlc-config/references/pr-body-example.md`
  (new), `skills/sdlc-config/scripts/output_lint.py`, `test/python/test_output_lint.py`,
  `skills/sdlc-ticket-kickoff/SKILL.md`, `skills/sdlc-epic-delivery/SKILL.md`.
- Every PR that kickoff or epic delivery creates is linted once more (under 1 s).
- Projects with their own PR template must add the three headings to the filled body, or the lint
  fails before `pr-create`.
