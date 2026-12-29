# Tasks

## 1. SKILL (`skills/` — Execute skills)
- [x] 1.1 Compress and route `skills/sdlc-epic-delivery/SKILL.md` (`<=200` lines, description `<=500` chars, `output_lint.py --kind pr` preserved) with `references/` split.
- [x] 1.2 Compress and route `skills/wild-frontend-designer/SKILL.md` (`<=200` lines, description `<=500` chars) with `references/` split.

## 2. TEST (`test/`)
- [x] 2.1 Remove `sdlc-epic-delivery` and `wild-frontend-designer` from `SKILL_LINES_BASELINE` and `wild-frontend-designer` from `DESCRIPTION_BASELINE` in `test/check_skills.py`.

## 3. Verification
- [x] 3.1 Run full verification gate (`output_lint.py` on all edited skills and references, `test/check_skills.py`, `py_compile`, `npm test`, `python3 -m unittest discover -s test/python`).
