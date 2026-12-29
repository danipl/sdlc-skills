# Proposal

**Ticket:** [SK-75](https://github.com/danipl/sdlc-skills/issues/75) — C1.5 SKILL: Compress and route Evaluate skills, trim all frontmatter descriptions, and remove baselines
`skip_specs: true` — internal skill wording, reference splitting, and static gate cleanup; evaluation workflows and output formats stay unchanged.

## Why

The 5 Evaluate skills (`sdlc-manual-test` 366 lines / 1,280-char description, `sdlc-pr-review` 267 lines, `sdlc-pr-feedback` 231 lines, `sdlc-pr-triage` 187 lines, `sdlc-release` 180 lines) still carry verbose prose, Mermaid diagrams, and oversized descriptions. Meanwhile `test/check_skills.py` still holds temporary `DESCRIPTION_BASELINE` and `SKILL_LINES_BASELINE` dicts.

## What Changes

### In Scope
- Compress and route these 5 skills to `<=200` lines each with frontmatter descriptions `<=500` chars (moving large templates or phase loops into `references/` where needed):
  - `skills/sdlc-manual-test/SKILL.md`
  - `skills/sdlc-pr-review/SKILL.md`
  - `skills/sdlc-pr-feedback/SKILL.md`
  - `skills/sdlc-pr-triage/SKILL.md`
  - `skills/sdlc-release/SKILL.md`
- Verify all 13 `SKILL.md` files are `<=200` lines and all 13 frontmatter descriptions are `<=500` chars.
- Delete `DESCRIPTION_BASELINE` and `SKILL_LINES_BASELINE` from `test/check_skills.py` (and update `test/python/test_check_skills.py` accordingly) so strict budgets apply to every skill with zero exceptions.
- Report final before-vs-after token totals across all 13 skills, frontmatter descriptions, and Step 0 startup loads in the PR body.

### Out of Scope
- Changing triage verdicts, review blockers, release workflows, or `output_lint.py` rules.

## Capabilities

### New Capabilities
- None (`skip_specs: true`).

### Modified Capabilities
- None (`skip_specs: true`).

## Impact

- Layers `SKILL`, `TEST`: updates the 5 Evaluate `SKILL.md` files, adds skill-local `references/*.md`, and removes temporary baselines from `test/check_skills.py` and `test/python/test_check_skills.py`.
- Builds on SK-71, SK-72, SK-73, and SK-74; completes Epic SK-70.
