# Proposal

skip_specs: true — repository tooling only. No living spec covers paired files; the change is in two helper scripts and the config schema.

## Why

[SK-33](https://github.com/danipl/sdlc-skills/issues/33). The `rules.paired_files` group "Skill
catalog" pairs `README.md` with `skills/sdlc-config/SKILL.md`. Both `pr_review_checks.py` and
`triage_signals.py` compare file names only, so every README edit without a `SKILL.md` edit is
flagged. In epic SK-19, PRs #25 and #26 changed other README sections and both raised a false BLOCKER.

## What Changes

- A side of a `paired_files` group is either a path string (whole file, as today) or
  `{ path, section }`, where `section` is a Markdown heading line such as `"## Skills"`.
- New shared matcher `skills/sdlc-config/scripts/paired_files.py`: given a base, a head, and a group,
  it returns the sides the diff touched.
- `pr_review_checks.py` and `triage_signals.py` use the matcher.
- `sdlc.template.yaml` and the `rules.paired_files` row of `step0.md` document the new form.
- `.agents/sdlc.yaml`: "Skill catalog" scopes `README.md` to `## Skills` and
  `skills/sdlc-config/SKILL.md` to `## Skill family` (maintainer approved in the grill).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None.

## Impact

- Files: `skills/sdlc-config/scripts/paired_files.py` (new), `skills/sdlc-pr-review/scripts/pr_review_checks.py`,
  `skills/sdlc-pr-triage/scripts/triage_signals.py`, `skills/sdlc-config/references/sdlc.template.yaml`,
  `skills/sdlc-config/references/step0.md`, `.agents/sdlc.yaml`, tests in `test/python/`.
- Projects with path-string groups see no change.
- Out of scope: line-regex scopes, and checking that two sections agree in content.
