# Tasks

## 1. Baseline measurement
- [x] 1.1 Record baseline startup token counts for `sdlc-ticket-kickoff` (`SKILL.md` + Step 0 files) and run baseline evals with `test/evals/run_evals.py --backend claude --skill sdlc-ticket-kickoff`.

## 2. SKILL (`skills/sdlc-ticket-kickoff/`)
- [x] 2.1 Create `skills/sdlc-ticket-kickoff/references/analyze-and-plan.md`, `kickoff-report.md`, and `implement-and-close.md` with terse agent-first phase instructions and report template.
- [x] 2.2 Rewrite `skills/sdlc-ticket-kickoff/SKILL.md` as a thin router (`<=180` lines, description `<=500` chars, no Mermaid, inline gates/invariants/resume router, explicit `MUST read` phase triggers).

## 3. TEST (`test/`)
- [x] 3.1 Remove `sdlc-ticket-kickoff` from `SKILL_LINES_BASELINE` and `DESCRIPTION_BASELINE` in `test/check_skills.py`.

## 4. Verification
- [x] 4.1 Re-measure startup tokens (verify `>=45%` cut) and re-run `test/evals/run_evals.py --backend claude --skill sdlc-ticket-kickoff`.
- [x] 4.2 Run full verification gate (`output_lint.py` including `skills/sdlc-ticket-kickoff/references/*.md`, `test/check_skills.py`, `py_compile`, `npm test`, `python3 -m unittest discover -s test/python`).
