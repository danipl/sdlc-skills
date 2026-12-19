# Tasks

## 1. INFRA

- [ ] 1.1 Redraw `.github/assets/banner-light.svg` and `banner-dark.svg` with three groups and gate marks. Verify: the `<text>` strings of both files are the same (`diff <(grep -o '>[^<]*</text>' banner-light.svg) <(grep -o '>[^<]*</text>' banner-dark.svg)` prints nothing), and both files open in a browser.

## 2. DOCS

- [ ] 2.1 Write `docs/VISION.md` with the six sections and the skill-to-part table (Decision D1). Verify: `python3 -I skills/sdlc-config/scripts/output_lint.py --kind artifact --template docs/VISION.md` prints `RESULT PASS`.
- [ ] 2.2 Update the README tagline, the paragraphs above the diagram, the three-lane diagram, and "Why" with a link to `docs/VISION.md`. Verify: every skill name appears in the diagram, and `python3 -I test/check_skills.py` prints `RESULT PASS`.
- [ ] 2.3 Link `docs/VISION.md` from `AGENTS.md`. Verify: the link resolves (`test -f docs/VISION.md`).
- [ ] 2.4 Fresh-reader test, agent half: a new agent gets only the README text above the first `##`. Verify: its answer names Define, Execute, Evaluate and says the human owns Define and Evaluate.

## 3. Verification gate

- [ ] 3.1 Run the verification gate (`lint`, `typecheck`, `test` from `.agents/sdlc.yaml`). Verify: every command passes.
