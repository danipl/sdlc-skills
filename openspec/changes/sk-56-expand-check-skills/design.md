# Design

## Context

`test/check_skills.py` is the offline static quality gate run in CI (`checks.yml`). All 13 skills under `skills/` already satisfy Step 0, `output-standard.md`, `## Decisions` on report templates, valid gate IDs from `skills/sdlc-config/references/autonomy.md`, and the living-spec references (`output_lint.py --kind pr` and `ticket-decisions.md`). Adding explicit checks in `test/check_skills.py` prevents future regressions without adding LLM calls.

## Goals / Non-Goals

**Goals:**
- Add 5 offline, fast check functions to `test/check_skills.py`: Step 0 presence, output standard and `## Decisions`, gate ID validity against `autonomy.md` section 2, living-spec guards, and `test/evals/scenarios/*.json` schema checks.
- Keep `CheckSkillsTest` in `test/python/test_check_skills.py` isolated by copying `test/evals/fixtures` and `test/evals/scenarios` into the temp repo when present, and add pass/fail unit tests for every new check.

**Non-Goals:**
- Executing live agents or editing `test/evals/run_evals.py`.
- Modifying any `skills/*/SKILL.md`, `AGENTS.md`, `.agents/sdlc.yaml`, or `.github/workflows/checks.yml`.

## Layer-by-Layer Changes

### 1. TEST (`test/`)
- `test/check_skills.py`:
  - `check_step0(names)`: for each skill except `sdlc-config`, verify `step0.md` and `sdlc_config.py ready --skill <name>` appear in `SKILL.md`.
  - `check_output_standard_and_decisions(names)`: verify every skill mentions `output-standard.md`; when `> **TL;DR**` appears in `SKILL.md`, verify `## Decisions` also appears.
  - `check_gate_ids(names)`: parse backticked gate IDs from `## 2. Gates` in `skills/sdlc-config/references/autonomy.md` (stopping before `## 3.`), then check every backticked token after `Guards:` in each skill's `Part:` line.
  - `check_living_spec_guards()`: verify `output_lint.py --kind pr` in `sdlc-ticket-kickoff` and `sdlc-epic-delivery`, and `ticket-decisions.md` in `sdlc-ticket-audit`.
  - `check_eval_scenarios(names)`: if `test/evals/scenarios/` exists under `ROOT`, parse each `*.json` file and verify it is a JSON object, `fixture` names an existing directory under `test/evals/fixtures/`, `assertions` is a non-empty list, and optional `skill` (when set) is in `names`.
- `test/python/test_check_skills.py`:
  - Copy `test/evals/fixtures` and `test/evals/scenarios` into `self.root` in `setUp()`.
  - Add failing-case unit tests for every new check (missing Step 0 link, missing `ready --skill`, missing `output-standard.md`, missing `## Decisions`, unknown gate ID, missing `output_lint.py --kind pr`, missing `ticket-decisions.md`, invalid scenario JSON, missing fixture, empty assertions, unknown `skill`).

### Invariants Check
- **Invariant 1 (Project-agnostic):** checks read from `ROOT` dynamically; no project-specific values hardcoded in skills.
- **Invariant 2 (Approval gates):** no skill gate is weakened; gate ID validation strengthens gate integrity.
- **Invariant 3 (Step 0):** directly enforced by `check_step0(names)`.

## Design Review

N/A — adds internal static check functions inside one test script (`test/check_skills.py`) and its unit tests (`test/python/test_check_skills.py`); no cross-layer code path, public interface, or state machine changes.

## Decisions

- **Ticket decision 1 (Epic 1 — Outcome & scope):** Deliver CI static guards in `test/check_skills.py` covering universal structural rules across all 13 skills.
- **Ticket decision 2 (Epic 4 — Feature & gate coverage matrix):** Enforce Step 0, `output-standard.md`, `## Decisions`, valid gate IDs against `autonomy.md` section 2, PR lint and audit contradiction guards, and eval scenario JSON schema validation.
- **Ticket decision 3 (Epic 9 — Verifiability):** Unit-test every new static check in `test/python/test_check_skills.py` with both passing and failing cases.
- **Report template detection for `## Decisions`:** Require `## Decisions` in `SKILL.md` whenever `> **TL;DR**` appears in `SKILL.md`, because `sdlc-pr-triage` renders its report in `triage_report.py` and `wild-frontend-designer` delegates close-out reports. Alternative: hardcode an exclusion list; rejected because detecting report templates scales automatically as skills are added.

## Risks / Trade-offs

- **Temp repo copies without `test/evals/`** → `check_eval_scenarios()` skips cleanly when `test/evals/scenarios/` does not exist in `ROOT`, while `CheckSkillsTest.setUp()` copies `test/evals/fixtures` and `test/evals/scenarios` so scenario checks are always exercised.

## Open Questions

None.
