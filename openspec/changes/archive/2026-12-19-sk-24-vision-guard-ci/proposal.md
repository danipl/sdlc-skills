# Proposal

skip_specs: true — repository tooling only. The checks guard files; they do not change what a skill does.

## Why

[SK-24](https://github.com/danipl/sdlc-skills/issues/24), part of epic [SK-19](https://github.com/danipl/sdlc-skills/issues/19).
After SK-21 to SK-23, the vision lives in four places: `docs/VISION.md`, the README first screen,
`principles.md`, and one Part line per SKILL.md. Nothing stops a new skill or a later edit from
dropping a piece of it, or from weakening a gate.

## What Changes

- `test/check_skills.py`, three new checks:
  - every SKILL.md has a valid `Part:` line (one or two of Define, Execute, Evaluate, then `· Guards:`);
  - `docs/VISION.md` and `skills/sdlc-config/references/principles.md` exist, and README links to both;
  - the README diagram (its `mermaid` blocks) names every skill;
  - `sdlc-ticket-kickoff/SKILL.md` links `ticket-decisions.md` and names `confirmed_decision`
    (added after the SK-23 review, with your yes).
- Unit tests for each check in `test/python/test_check_skills.py`.
- `.agents/sdlc.yaml` gets one `review.blockers` rule: "A change that removes or weakens a gate, a
  critical decision category, or a SKILL.md Part line is a BLOCKER."
- After this lands: release 0.5.0 with `sdlc-release` (you approve before it is published).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None.

## Impact

- Files: `test/check_skills.py`, `test/python/test_check_skills.py`, `.agents/sdlc.yaml`.
- CI (`.github/workflows/checks.yml` already runs `check_skills.py`) fails on a missing piece of the vision.
- Builds on [SK-21](https://github.com/danipl/sdlc-skills/issues/21), [SK-22](https://github.com/danipl/sdlc-skills/issues/22), and [SK-23](https://github.com/danipl/sdlc-skills/issues/23).
- Out of scope: judging the meaning of the vision text in a script.
