# Tasks

## 1. SKILL

- [x] 1.1 `skills/sdlc-config/references/step0.md` 0.7: add the skip rule by tree SHA with `$SCRATCH/gate-passed.txt`, clean worktree only, one line for a skip. Verify: `output_lint.py --kind artifact --template` prints `RESULT PASS`.
- [x] 1.2 `skills/sdlc-epic-delivery/SKILL.md` Phase 3.2 and Phase 4 step 3: one fresh worker per subtask when the harness offers workers; replace the "cold start" sentence with the measured reason; the brief defines the worker report. Verify: `grep -c "cold start"` prints 0.
- [x] 1.3 `skills/sdlc-epic-delivery/SKILL.md` Phase 5: add a facts table with `Workers` and `Gate runs` (run, skipped). Verify: `wc -l` is under 500.

## 2. Verification

- [x] 2.1 Run the verification gate. Verify: every command prints PASS.
