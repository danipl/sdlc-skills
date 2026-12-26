# Proposal

**Ticket:** [SK-68](https://github.com/danipl/sdlc-skills/issues/68) — INFRA: Trigger live evals from PR comments for repo owner and admins
`skip_specs: true` — internal CI workflow under `.github/workflows/evals.yml`, docs in `test/evals/README.md`, and offline unit tests in `test/python/test_evals.py`.

## Why

Running live LLM evals on a pull request currently requires opening the GitHub Actions tab and selecting the PR branch manually. Maintainers want to trigger evals directly from the PR conversation with `/evals` while ensuring only the repository owner and repository admins can trigger runs and access `environment: evals` secrets.

## What Changes

### In Scope
- Update `.github/workflows/evals.yml` to accept `issue_comment` (`types: [created]`) alongside `workflow_dispatch`:
  - `authorize` job (no `environment: evals`, no secrets): verifies the comment is on a PR, starts with `/evals`, and verifies `gh api repos/<repo>/collaborators/<commenter>/permission --jq .permission == "admin"`. Validates optional arguments (`/evals`, `/evals <tag>`, `/evals all`, `/evals skill:<name>`) against `^[a-z0-9-]+$` and resolves the PR head SHA.
  - `live-evals` job (`needs: authorize`, `environment: evals`): checks out the resolved commit SHA, runs `python3 -I test/evals/run_evals.py --backend provider`, uploads `test/evals/output/` (`if: always()`), and posts the pass/fail summary table plus run URL back to the PR.
- Keep `.github/workflows/checks.yml` untouched and LLM-free.
- Document `/evals` PR comment usage and admin-only security in `test/evals/README.md`.
- Add offline unit tests in `test/python/test_evals.py` verifying the `issue_comment` trigger, admin permission check, secret isolation between jobs, and `checks.yml` remaining LLM-free.

### Out of Scope
- Allowing non-admin collaborators or fork authors to trigger evals.
- Running evals automatically on `pull_request` open or push events.

## Capabilities

### New Capabilities
- None (`skip_specs: true`).

### Modified Capabilities
- None (`skip_specs: true`).

## Impact

- Layer `INFRA` and `TEST`: updates `.github/workflows/evals.yml`, `test/evals/README.md`, and `test/python/test_evals.py`.
