# Tasks

## 1. SKILL

- [x] 1.1 Replace the default PR body in `skills/sdlc-config/references/integration.md` "Publish" step 3 with the 6 parts, the writing rule, the PR template rule, and the lint step before `pr-create`. Verify: `output_lint.py --kind artifact --template` on the file prints `RESULT PASS`.
- [x] 1.2 Write `skills/sdlc-config/references/pr-body-example.md`: PR #28 rewritten with the new body, naming its 2 non-functional effects. Verify: the body in the file passes `output_lint.py --kind pr`.
- [x] 1.3 `skills/sdlc-ticket-kickoff/SKILL.md` and `skills/sdlc-epic-delivery/SKILL.md`: lint `$SCRATCH/pr-body.md` with `--kind pr` before `pr-create`. Verify: `wc -l skills/sdlc-ticket-kickoff/SKILL.md` is under 500; `grep -c "kind pr"` is 1 or more in both files.
- [x] 1.4 Name `--kind pr` in `skills/sdlc-config/references/output-standard.md` section 9. Verify: `output_lint.py --kind artifact --template` prints `RESULT PASS`.

## 2. SCRIPT

- [x] 2.1 Add `pr` to `--kind` and `check_pr_sections` in `skills/sdlc-config/scripts/output_lint.py`. Verify: a body without `## Non-functional impact` prints `missing 'Non-functional impact' section` and `RESULT FAIL`.

## 3. TEST

- [x] 3.1 Add tests to `test/python/test_output_lint.py`: full body passes, each missing section fails, empty section fails, level 3 headings pass, the worked example passes. Verify: `python3 -m unittest discover -s test/python` passes.

## 4. Verification

- [x] 4.1 Run the verification gate. Verify: every command prints PASS.
