# Tasks: [SK-94] Ask for auto mode at the start of a session

## 1. SKILL — shared rules

- [x] 1.1 Update `step0.md` section 0.5 and `autonomy.md` sections 1 and 2; verify with `output_lint.py --kind artifact --template`
- [x] 1.2 Update the `auto_mode` comments in `sdlc.template.yaml`; verify with `python3 -m unittest discover -s test/python`
- [x] 1.3 Update the auto mode invariant in `sdlc-grill/SKILL.md` and remove the `auto-mode` trigger from `sdlc-epic-delivery/SKILL.md`; verify with `python3 -I test/check_skills.py`

## 2. SCRIPT — mode line

- [x] 2.1 Add `auto_mode_line` to `sdlc_config.py` and print it in `ready`; verify with `python3 -m py_compile` and task 3.1

## 3. TEST

- [x] 3.1 Add unit tests for `ask`, `on (sdlc.yaml)`, `off (CI)`, the two skills with no line, and the not-ready case; verify with `python3 -m unittest discover -s test/python`
- [x] 3.2 Add static checks for the question, the session rule, the grill rule, and the epic trigger; verify with `python3 -I test/check_skills.py`
- [x] 3.3 Add "auto mode off" to the 12 affected prompts and add scenarios for the question, an on signal, and a saved `true`; verify with `run_evals.py --list` and `check_skills.py`
- [x] 3.4 Remove `CI` from the live test agent environment; verify with a unit test
- [x] 3.5 Run the new scenarios with a live agent, and record the result
- [x] 3.6 State in `sdlc-pr-feedback` that the linted report is sent verbatim; verify with repeated live runs of `pr-feedback-verdicts-and-stop`

## 4. DOCS

- [x] 4.1 Update the invariant in `.agents/sdlc.yaml` and the auto mode paragraph in `AGENTS.md`; verify with `sdlc_config.py ready` and `output_lint.py`
- [x] 4.2 Update the auto mode section in `README.md` and the live test notes in `test/evals/README.md`; verify with `output_lint.py`

## 5. Verification

- [x] 5.1 Run every command in `commands.lint`, `commands.typecheck`, and `commands.test`
