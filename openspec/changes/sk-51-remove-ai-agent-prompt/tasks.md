# Tasks

## 1. SKILL — Remove `ai-agent-prompt.md` and skill references

- [x] 1.1 Delete `skills/sdlc-config/references/ai-agent-prompt.md` and remove its description mention and shared-reference table row in `skills/sdlc-config/SKILL.md`; verify the file is gone and `output_lint.py --kind artifact --template skills/sdlc-config/SKILL.md` passes.
- [x] 1.2 Remove all `AI Agent Prompt` sections, rules, quality gate checks, and report mentions from `skills/sdlc-ticket-create/SKILL.md`; verify zero `AI Agent Prompt` or `ai-agent-prompt` matches in the file and `output_lint.py --kind artifact --template skills/sdlc-ticket-create/SKILL.md` passes.
- [x] 1.3 Update `skills/sdlc-ticket-kickoff/SKILL.md` Phase 3 step 1 to remove prompt extraction and ignore extra trailing sections on older tickets. Rename the alignment table row to `Ticket usable as-is`, verify zero `AI Agent Prompt` or `ai-agent-prompt` matches, and run `output_lint.py --kind artifact --template skills/sdlc-ticket-kickoff/SKILL.md`.
- [x] 1.4 Remove `AI Agent Prompt` mentions from `skills/sdlc-pr-review/SKILL.md` (description, metadata workflow, and full-review output instruction); verify zero matches in the file and `output_lint.py --kind artifact --template skills/sdlc-pr-review/SKILL.md` passes.
- [x] 1.5 Remove `AI Agent Prompt` from `skills/sdlc-ticket-audit/SKILL.md` (`UPDATE` criteria, consistency checks table and report table renumbered 1–10, and apply step 2); verify zero matches in the file and `output_lint.py --kind artifact --template skills/sdlc-ticket-audit/SKILL.md` passes.
- [x] 1.6 Remove `/ AI Agent Prompt` from the umbrella ticket body checklist in `skills/wild-frontend-designer/SKILL.md`; verify zero matches in the file and `output_lint.py --kind artifact --template skills/wild-frontend-designer/SKILL.md` passes.
- [x] 1.7 Run repository-wide grep confirming zero `AI Agent Prompt` or `ai-agent-prompt` matches under `skills/` and `README.md`, and run the full CI verification gate (`npm test`, `python3 -I test/check_skills.py`, `python3 -m unittest discover -s test/python`, and template lint across `README.md`, `skills/*/SKILL.md`, and `skills/sdlc-config/references/*.md`).
