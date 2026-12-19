# Tasks

## 1. SCRIPT

- [ ] 1.1 Add `skills/sdlc-config/scripts/paired_files.py` with `sides`, `section_range`, `hunks`, `touched_sides`, and `touched_in_repo`. Verify: `python3 -m py_compile skills/sdlc-config/scripts/paired_files.py`.
- [ ] 1.2 Use the matcher in `skills/sdlc-pr-review/scripts/pr_review_checks.py`. Verify: the review tests in 3.2 pass.
- [ ] 1.3 Use the matcher in `skills/sdlc-pr-triage/scripts/triage_signals.py`. Verify: the triage test in 3.3 passes.

## 2. SKILL

- [ ] 2.1 Document `{ path, section }` in `skills/sdlc-config/references/sdlc.template.yaml` and the `rules.paired_files` row of `skills/sdlc-config/references/step0.md`. Verify: `output_lint.py --kind artifact --template` passes on `step0.md`.

## 3. TEST

- [ ] 3.1 Add `test/python/test_paired_files.py`: whole-file side, edit inside the section, edit outside it, removed line, renamed heading, missing heading (fail closed), nested heading, heading-like line inside a code fence. Verify: `python3 -m unittest discover -s test/python` passes.
- [ ] 3.2 Add review tests: a README edit outside `## Skills` passes the paired row; an edit inside it fails. Verify: same command.
- [ ] 3.3 Add a triage test: the `paired_files` reason appears only for a touched section. Verify: same command.

## 4. DOCS

- [ ] 4.1 Scope the "Skill catalog" group in `.agents/sdlc.yaml`. Verify: `python3 -I skills/sdlc-pr-review/scripts/pr_review_checks.py origin/main` shows the Skill catalog row as PASS on this branch.

## 5. Verification gate

- [ ] 5.1 Run `lint`, `typecheck`, and `test` from `.agents/sdlc.yaml`. Verify: every command passes.
