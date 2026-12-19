# Proposal

## Why

[SK-43](https://github.com/danipl/sdlc-skills/issues/43). Release Please builds the changelog only
from Conventional Commit subjects on `main`. With squash merge, GitHub uses the PR title as the
commit subject, and the skills build the PR title from `pr_title_pattern` (`[{ID}] {title}`). So
SK-31 (#32) and SK-36 (#40) landed as `[SK-31] ...` and `[SK-36] ...`, and release PR #39 (0.6.0)
lists only SK-33. Nothing checks the title before the merge.

## What Changes

- With `merge_method: squash`, the PR title and the squash subject both come from
  `repo.squash_title_pattern`. `repo.pr_title_pattern` is used only for `merge` and `rebase`.
- `pr-merge` always passes the squash title: `--subject` (GitHub) or `--squash-message` (GitLab).
- `sdlc_config.py ready` fails, when `release.mode: release_please`, on a `squash_title_pattern`
  that does not start with `{cc_type}`, and on `integration: pr` with a `merge_method` other than
  `squash`.
- `sdlc_config.py ready` prints a `WARN` line (not a failure) when `pr_title_pattern` is set together
  with squash merge, because the key is ignored.
- `output_lint.py --kind commit --landing` fails a subject that is not Conventional when
  `release.mode: release_please`. Kickoff, epic delivery, and pr-review run it on the title before
  `pr-create` and `pr-merge`.
- The template, the example configs, `integration.md`, `code-host.md`, and `output-standard.md`
  section 8 state the same rule.
- This repository: a `pr-title` job in `.github/workflows/checks.yml` fails a PR whose title is not
  Conventional.

## In Scope / Out of Scope

In scope: the list above.

Out of scope:
- The format of commits on the ticket branch: they keep `[{ID}] {summary}`, and `--kind commit`
  without `--landing` does not change.
- Rewriting the git history of `main`.
- Restoring the SK-31 and SK-36 entries in 0.6.0 (a one-time manual step before #39 merges).
- `release.mode: auto`: the new `ready` rules read only `release_please`, as the ticket says.

## Drift reconciliation

None. The code matches the ticket text at `98137c4`.

## Capabilities

### New Capabilities

- `landing-commit-title`: which pattern builds the landing title, and the checks that stop a
  non-Conventional one under Release Please.

### Modified Capabilities

None.

## Impact

- Files: `skills/sdlc-config/scripts/sdlc_config.py`, `skills/sdlc-config/scripts/output_lint.py`,
  `skills/sdlc-config/references/{sdlc.template.yaml,integration.md,code-host.md,output-standard.md}`,
  `skills/sdlc-config/examples/youtrack-pr.yaml`, three `SKILL.md` files,
  `.github/workflows/checks.yml`, tests in `test/python/`.
- A project with `release_please` and a `[{ID}]` squash title now fails `ready` until it fixes the
  pattern. That is the goal of the ticket.
