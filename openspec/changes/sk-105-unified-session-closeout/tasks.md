# Tasks: SK-105 Unified State-Aware Session Close-Out

## 1. SKILL

- [x] 1.1 Add the unified **Session close-out** section (teardown via `stack_stop.py`, `{{research.dir}}` cleanup, state-aware publish vs land, and parent epic auto-close) to `skills/sdlc-config/references/integration-pr.md` and `skills/sdlc-config/references/integration-direct.md`.
- [x] 1.2 Wire close-out triggers and instructions into `skills/sdlc-ticket-kickoff/SKILL.md`, `skills/sdlc-ticket-kickoff/references/implement-and-close.md`, `skills/sdlc-pr-review/SKILL.md`, and `skills/sdlc-pr-review/references/review-report.md` (keeping frontmatter triggers unique and `SKILL.md` <= 200 lines).
- [x] 1.3 Update `skills/sdlc-config/references/research-gate.md` to note that session close-out deletes `{{research.dir}}`.

## 2. Verification

- [x] 2.1 Run `npm test`, `python3 test/check_skills.py`, `python3 -m unittest discover -s test/python`, and `output_lint.py --kind artifact --template` on all edited skills and references.
