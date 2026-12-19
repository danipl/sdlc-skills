# Tasks

## 1. SCRIPT

- [x] 1.1 Add `decisions_section(rows)` to `triage_gate.py`: a `Decision | Made by | Where` table, or `N/A — no decisions` for no rows, with `|` escaped. Verify: `python3 -m py_compile skills/sdlc-pr-triage/scripts/triage_gate.py` passes.
- [x] 1.2 Call it from `render()` with the verdict, YES/UNSURE answers, and overrides, before the marker. Verify: a rendered HUMAN_REVIEW `triage.md` has `## Decisions` before `**Next step:**`.
- [x] 1.3 Call it from `fallback_report()` with the verdict row. Verify: the fallback report has `## Decisions`.

## 2. TEST

- [x] 2.1 Add tests to `test/python/test_triage.py` that run `output_lint.py --kind report` on AUTO_MERGE, HUMAN_REVIEW, BLOCKED, and fallback reports, and check the empty-rows `N/A` line. Verify: `python3 -m unittest discover -s test/python` passes.

## 3. Verification gate

- [x] 3.1 Run the verification gate (`lint`, `typecheck`, `test` from `.agents/sdlc.yaml`). Verify: every command passes.
