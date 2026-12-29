# Tasks

## 1. SKILL (`skills/` — Define skills)
- [ ] 1.1 Compress and route `skills/sdlc-config/SKILL.md` (`<=200` lines, description `<=500` chars, `## Skill family` in sync with `README.md`).
- [ ] 1.2 Compress and route `skills/sdlc-grill/SKILL.md` (`<=200` lines, description `<=500` chars) with `references/` split.
- [ ] 1.3 Compress and route `skills/sdlc-ticket-create/SKILL.md` (`<=200` lines, description `<=500` chars) with `references/` split.
- [ ] 1.4 Compress and route `skills/sdlc-ticket-research/SKILL.md` (`<=200` lines, description `<=500` chars) with `references/` split.
- [ ] 1.5 Compress and route `skills/sdlc-ticket-audit/SKILL.md` (`<=200` lines, description `<=500` chars, `ticket-decisions.md` preserved) with `references/` split.

## 2. TEST (`test/`)
- [ ] 2.1 Remove the 5 Define skills from `SKILL_LINES_BASELINE` and `sdlc-config` from `DESCRIPTION_BASELINE` in `test/check_skills.py`.

## 3. Verification
- [ ] 3.1 Run full verification gate (`output_lint.py` on all edited skills and references, `test/check_skills.py`, `py_compile`, `npm test`, `python3 -m unittest discover -s test/python`).
