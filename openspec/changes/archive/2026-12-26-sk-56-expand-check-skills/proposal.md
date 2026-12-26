# Proposal

**Ticket:** [SK-56](https://github.com/danipl/sdlc-skills/issues/56) — E1.1 TEST: Expand `check_skills.py` with universal structural guards and eval schema checks
`skip_specs: true` — internal static checks and unit tests under `test/`; runtime skill behavior does not change.

## Why

`test/check_skills.py` checks frontmatter, links, triggers, `Part:` lines, and `sdlc-ticket-kickoff`'s `decision_guard`, but it does not catch universal structural regressions across all 13 skills (removing Step 0, dropping `output-standard.md` or `## Decisions`, inventing unknown gate IDs, or breaking living-spec rules in `sdlc-ticket-kickoff`, `sdlc-epic-delivery`, and `sdlc-ticket-audit`). It also does not validate `test/evals/scenarios/*.json` files in CI.

## What Changes

### In Scope
- Add 5 static check groups to `test/check_skills.py`:
  - Step 0 presence: every skill except `sdlc-config` links `step0.md` and names `sdlc_config.py ready --skill <name>`.
  - Output standard and `## Decisions`: every skill references `output-standard.md`, and every skill whose `SKILL.md` contains a report template (`> **TL;DR**`) includes a `## Decisions` heading.
  - Gate ID validity: every gate ID in `Part: ... · Guards: <ids>` exists in `skills/sdlc-config/references/autonomy.md` section 2 (`## 2. Gates`).
  - Living-spec guards: `sdlc-ticket-kickoff` and `sdlc-epic-delivery` reference `output_lint.py --kind pr`; `sdlc-ticket-audit` references `ticket-decisions.md`.
  - Eval scenario schema check: every `test/evals/scenarios/*.json` is valid JSON, references an existing fixture under `test/evals/fixtures/`, has a non-empty `assertions` list, and (when `skill` is set) names a real skill under `skills/`.
- Add positive and negative unit tests for each new check group in `test/python/test_check_skills.py`.

### Out of Scope
- Live LLM execution or changes to `test/evals/run_evals.py`.
- Modifying `skills/*/SKILL.md` (all 13 skills already satisfy the new checks on `origin/main`).
- Changing `.github/workflows/checks.yml`, `AGENTS.md`, or `.agents/sdlc.yaml`.

## Capabilities

### New Capabilities
- None (`skip_specs: true`).

### Modified Capabilities
- None (`skip_specs: true`).

## Impact

- Layer `TEST`: updates `test/check_skills.py` and `test/python/test_check_skills.py`.
- Runs automatically in existing CI (`checks.yml` runs `python -I test/check_skills.py` and `python -m unittest discover -s test/python -v`) with zero LLM cost.
