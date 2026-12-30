# AGENTS.md

Rules for any AI agent or person who changes this repository. Provider files (`CLAUDE.md` and
others) only point here.

## The idea

- **Define** — the human states the question: the idea, the ticket, the plan.
- **Execute** — the AI does the work: code, tests, specs, reports.
- **Evaluate** — the human checks the result: manual test, review, release.

Gates and critical decisions are the points where the human keeps control. The full reasoning is
in [`docs/VISION.md`](docs/VISION.md).

In auto mode, skills pass the routine gates listed in
[`autonomy.md`](skills/sdlc-config/references/autonomy.md) section 2 with the existing recommendation.
Per-check developer answers, manual mode, explicit `autonomy.gates` `ask` overrides, and every critical
decision category still stop. Without a signal from the user, a skill asks once per session whether to
activate auto mode.

## Rules for contributors

1. Open an issue that describes the problem and the project situation where it showed up.
2. Keep skills project-agnostic: a project value belongs in `.agents/sdlc.yaml`, not in a skill.
3. A new tracker or code host goes in a new adapter file that implements every operation of
   [`tracker-contract.md`](skills/sdlc-config/references/tracker-contract.md) or
   [`code-host.md`](skills/sdlc-config/references/code-host.md).
4. Lint what you write:
   `python3 -I skills/sdlc-config/scripts/output_lint.py --kind artifact --template <file>`.
5. Keep each `SKILL.md` as a terse agent-first router (`<=200` lines, frontmatter description `<=500` chars target / `1,024` hard cap, no Mermaid diagrams in `SKILL.md`). Keep gates, invariants, and `Part:` lines inline; put phase details and report templates in `references/` with explicit `MUST read` triggers.
6. Run the checks that CI runs before you push (they need PyYAML: `python3 -m pip install pyyaml`):
   `npm test`, `python3 -I test/check_skills.py`, and `python3 -m unittest discover -s test/python`.

## Working in this repository

- This repository runs its own skills. Its settings are in `.agents/sdlc.yaml`, and its plans are
  OpenSpec changes under `openspec/`.
- `.agents/skills/` and `.claude/skills/` hold installed copies of the skills and are not committed.
  Install them with the npm installer, and the OpenSpec skills with `openspec init`.
- Edit skills only under `skills/`.
