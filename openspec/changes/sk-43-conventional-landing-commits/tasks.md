# Tasks

## 1. SKILL

- [ ] 1.1 In `skills/sdlc-config/references/sdlc.template.yaml`, say that squash merge takes the PR title from `squash_title_pattern`, and comment out `pr_title_pattern` as the `merge` / `rebase` title. Verify: `python3 -I skills/sdlc-config/scripts/sdlc_config.py ready` on a copy of the template prints no `WARN`.
- [ ] 1.2 In `integration.md` (Commit titles, Publish step 3, Land step 2), `code-host.md` (`pr-merge` always passes the title on squash), and `output-standard.md` section 8, state the same rule and the `--landing` lint. Verify: `output_lint.py --kind artifact --template` passes on the three files.
- [ ] 1.3 In `sdlc-ticket-kickoff`, `sdlc-epic-delivery`, and `sdlc-pr-review` `SKILL.md`, lint the title with `--kind commit --landing` before `pr-create` and `pr-merge`. Verify: `python3 -I test/check_skills.py` passes.
- [ ] 1.4 Remove the ignored `pr_title_pattern` from `skills/sdlc-config/examples/youtrack-pr.yaml`. Verify: the example test in 3.1 passes with no `WARN`.

## 2. SCRIPT

- [ ] 2.1 In `skills/sdlc-config/scripts/sdlc_config.py`, add `release_problems` (two failures) to `readiness`, add `warnings`, and print `WARN` lines in `ready`. Verify: `python3 -m py_compile skills/sdlc-config/scripts/sdlc_config.py`.
- [ ] 2.2 In `skills/sdlc-config/scripts/output_lint.py`, add `--landing` and `is_conventional`; fail a non-Conventional subject when `release.mode: release_please`. Verify: `python3 -m py_compile skills/sdlc-config/scripts/output_lint.py`.

## 3. TEST

- [ ] 3.1 In `test/python/test_sdlc_config.py`, test both failures, their absence for other release modes, the `WARN` line, and that every example has no warning. Verify: `python3 -m unittest discover -s test/python` passes.
- [ ] 3.2 In `test/python/test_output_lint.py`, test `[SK-1] Add x` fails and `feat(SK-1): Add x` passes with `--landing` under `release_please`, and both pass without `--landing` or under another mode. Verify: same command.

## 4. INFRA

- [ ] 4.1 Add a `pr-title` job to `.github/workflows/checks.yml` that runs `output_lint.py --kind commit --landing` on the PR title, passed through an environment variable; add the `edited` event type. Verify: run the job's command locally on `[SK-1] Add x` (fails) and `feat(SK-43): Add x` (passes).

## 5. Verification gate

- [ ] 5.1 Run `lint`, `typecheck`, and `test` from `.agents/sdlc.yaml`. Verify: every command passes.
