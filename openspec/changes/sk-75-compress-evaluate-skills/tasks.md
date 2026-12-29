# Tasks

## 1. SKILL (`skills/` — Evaluate skills)
- [ ] 1.1 Compress and route `skills/sdlc-manual-test/SKILL.md` (`<=200` lines, description `<=500` chars) with `references/` split.
- [ ] 1.2 Compress and route `skills/sdlc-pr-review/SKILL.md` (`<=200` lines, description `<=500` chars) with `references/` split.
- [ ] 1.3 Compress and route `skills/sdlc-pr-feedback/SKILL.md` (`<=200` lines, description `<=500` chars) with `references/` split.
- [ ] 1.4 Compress `skills/sdlc-pr-triage/SKILL.md` (`<=200` lines, description `<=500` chars, no Mermaid).
- [ ] 1.5 Compress `skills/sdlc-release/SKILL.md` (`<=200` lines, description `<=500` chars, no Mermaid).

## 2. TEST (`test/`)
- [ ] 2.1 Verify all 13 `SKILL.md` files are `<=200` lines and all 13 descriptions are `<=500` chars.
- [ ] 2.2 Delete `DESCRIPTION_BASELINE` and `SKILL_LINES_BASELINE` from `test/check_skills.py` and update `test/python/test_check_skills.py`.

## 3. Verification
- [ ] 3.1 Record final before-vs-after token totals (all 13 skills, frontmatter descriptions, Step 0 startup loads).
- [ ] 3.2 Run full verification gate (`output_lint.py` on all edited skills and references, `test/check_skills.py` with zero errors and zero description warnings, `py_compile`, `npm test`, `python3 -m unittest discover -s test/python`).
