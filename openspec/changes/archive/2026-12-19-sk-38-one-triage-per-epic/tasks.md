# Tasks

## 1. SKILL

- [x] 1.1 `skills/sdlc-epic-delivery/SKILL.md` intro, stop list, Phase 3.1, 3.3: epic branch from the default branch in `pr` mode; subtask branches from it; ready or draft asked once for the epic PR. Verify: `grep -n "epic branch"` shows the Phase 3.1 step.
- [x] 1.2 `skills/sdlc-epic-delivery/SKILL.md` Phase 4 step 5: subtask lands on the epic branch (automatic review, gate, squash, push the epic branch, ticket `review`); after the last subtask the epic PR (SK-36 body, `--kind pr`), one triage, merge with rebase or the fallback, close tickets. `direct` unchanged. Verify: no line says one PR per subtask.
- [x] 1.3 `skills/sdlc-epic-delivery/SKILL.md` Phase 0, "Ticket stages", Phase 5: resume rows for the epic branch and the epic PR; `done` when the epic PR merges; report row for the epic PR. Verify: `wc -l` is under 500.
- [x] 1.4 `skills/sdlc-config/references/integration.md`: an "Epic PR" section (target of the epic triage, merge method, closes lines). Verify: `output_lint.py --kind artifact --template` prints `RESULT PASS`.
- [x] 1.5 `skills/sdlc-pr-triage/SKILL.md` Step 1: the epic PR is the triage target for an epic. Verify: `output_lint.py --kind artifact --template` prints `RESULT PASS`.

## 2. Verification

- [x] 2.1 Run the verification gate. Verify: every command prints PASS.
