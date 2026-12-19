# Design

## Context

See `proposal.md` for the reason. This plan describes the code as it will be after SK-21, SK-22, and
SK-23 land: `docs/VISION.md` exists, every SKILL.md has a Part line, and README links to `docs/VISION.md`
and `principles.md`. Facts today:

- `test/check_skills.py` runs 5 checks (frontmatter, links, paths, skill names, catalog) and ends with
  `RESULT PASS` or `RESULT FAIL` (`test/check_skills.py:291`).
- `main(argv)` accepts another root folder as `argv[1]` (`test/check_skills.py:266`). The unit tests
  copy `skills/`, `README.md`, `LICENSE`, `.github/`, and `docs/` to a temporary folder and add one
  problem (`test/python/test_check_skills.py:17`).
- `.agents/sdlc.yaml` has no `review` section yet. The template has `review.blockers: []`.

## Goals / Non-Goals

**Goals:**
- CI fails when a Part line, `docs/VISION.md`, `principles.md`, a README link to them, or a skill in
  the README diagram goes missing.
- `sdlc-pr-review` treats a weakened gate as a BLOCKER.

**Non-Goals:**
- No check of what the vision text says. The checks are static: no network, no model.

## Layers

| Layer | Change |
| :--- | :--- |
| SKILL | None |
| SCRIPT | None |
| CLI | None |
| TEST | `test/check_skills.py`: `check_part_lines`, `check_vision_files`, `check_diagram`, `check_decision_guard`; tests in `test/python/test_check_skills.py` |
| INFRA | None (`checks.yml` already runs the script) |
| DOCS | `.agents/sdlc.yaml`: `review.blockers` rule |

Paired files: none of the "Skill catalog" files changes.

Invariants: no skill text changes. The new blocker rule protects the second invariant (approval gates).

## File changes

| File | Change |
| :--- | :--- |
| `test/check_skills.py` | 4 new check functions called from `main`; docstring lists them |
| `test/python/test_check_skills.py` | 6 new tests: kickoff without the `ticket-decisions.md` link, no Part line, bad part name, missing `docs/VISION.md` link, missing `principles.md` file, skill missing from the diagram |
| `.agents/sdlc.yaml` | `review: { blockers: ["A change that removes or weakens a gate, a critical decision category, or a SKILL.md Part line is a BLOCKER."] }` |

## Design Review

N/A — three checks added inside `test/check_skills.py`, a test script; its command line and its `RESULT` output stay the same, and no other code calls it.

## Decisions

- **D1. Part line rule.** The regex is `^Part: (Define|Execute|Evaluate)(, (Define|Execute|Evaluate))? · Guards: \S`,
  matched in the first 5 lines after the `# ` title. The order of two parts follows the flow
  (Define before Execute before Evaluate).
- **D2. Diagram check reads only `mermaid` blocks of README.** Each skill name must appear inside one
  of them, so the skill table cannot satisfy it by accident.
- **D3. The blocker rule goes into `.agents/sdlc.yaml` by hand in this change.** It is one line in a
  section that does not exist yet. The epic proposal shows you the exact text, which is the consent
  that `sdlc-config` would ask for. This is a `rules_change`, so triage asks for your review on this PR.
- **D4. Release after landing.** You chose to run `sdlc-release` at the end of the epic run. It stops
  for your yes before it publishes 0.5.0.

- **D5. Kickoff decision guard (added after the SK-23 review, with your yes).** `check_decision_guard`
  fails when `skills/sdlc-ticket-kickoff/SKILL.md` does not link `ticket-decisions.md` or does not
  name `confirmed_decision`. It protects the stop that SK-23 added; it does not judge its wording.

## Risks / Trade-offs

- [A Part line with an unknown gate id] The regex does not check gate ids. → `sdlc-pr-review` reads
  them against `autonomy.md`; a script check would duplicate that list.
- [Rules change on the same PR as the checks] → Triage flags `.agents/sdlc.yaml`, so you review the
  PR before it merges.
