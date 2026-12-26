# Tasks

## 1. INFRA — Update `.github/workflows/evals.yml`

- [ ] 1.1 Add `issue_comment: types: [created]` trigger and secret-free `authorize` job checking PR context, `/evals` prefix, Collaborators Permission API (`permission == "admin"`), strict argument validation (`^[a-z0-9-]+$`), and PR `head.sha` resolution.
- [ ] 1.2 Wire `live-evals` to `needs: authorize` (`if: needs.authorize.outputs.allowed == 'true'`), check out `needs.authorize.outputs.ref`, run `run_evals.py --backend provider`, upload `test/evals/output/`, and post the pass/fail summary comment back to the PR.

## 2. DOCS & TEST — README, unit tests, and verification

- [ ] 2.1 Document `/evals` PR comment usage and admin-only security in `test/evals/README.md` (lint with `output_lint.py --kind artifact --template`).
- [ ] 2.2 Add offline unit tests in `test/python/test_evals.py` covering `issue_comment` trigger, `authorize` job secret isolation, `admin` permission check, and `checks.yml` remaining LLM-free.
- [ ] 2.3 Run the full verification gate (`output_lint.py`, `test/check_skills.py`, `py_compile`, `unittest`, `npm test`).
