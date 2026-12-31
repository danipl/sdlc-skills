# Tasks: SK-104 Pre-Implementation Model-Switch Stop and Full OpenSpec Skill Routing

## 1. SKILL

- [x] 1.1 Update `skills/sdlc-config/references/autonomy.md` so `plan.approve` is `— always asks` in section 2 and listed in section 4 ("What auto mode never skips").
- [x] 1.2 Update `skills/sdlc-ticket-kickoff/SKILL.md`, `skills/sdlc-ticket-kickoff/references/kickoff-report.md`, `skills/sdlc-epic-delivery/SKILL.md`, and `skills/sdlc-epic-delivery/references/waves-and-reports.md` to always stop at `plan.approve` (including in auto mode) and display a clear model-switch warning.
- [x] 1.3 Update `skills/sdlc-config/references/openspec.md` to include `openspec-verify-change` alongside `openspec-explore`, `openspec-propose`, `openspec-apply-change`, and `openspec-archive-change` with CLI fallbacks.
- [x] 1.4 Route matching OpenSpec stages through companion skills (with `openspec.md` CLI fallback) in `skills/sdlc-grill/SKILL.md`, `skills/sdlc-ticket-kickoff/references/analyze-and-plan.md`, `skills/sdlc-ticket-kickoff/references/implement-and-close.md`, `skills/sdlc-epic-delivery/references/waves-and-reports.md`, `skills/sdlc-pr-review/SKILL.md`, `skills/sdlc-config/references/integration-pr.md`, and `skills/sdlc-config/references/integration-direct.md`.

## 2. Verification

- [x] 2.1 Run `npm test`, `python3 test/check_skills.py`, `python3 -m unittest discover -s test/python`, and `output_lint.py --kind artifact --template` on all edited skills and references.
