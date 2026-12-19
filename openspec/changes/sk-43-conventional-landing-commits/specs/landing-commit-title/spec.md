## ADDED Requirements

### Requirement: One title source for squash merge

With `repo.merge_method: squash`, the skills MUST build the PR title and the squash commit subject
from `repo.squash_title_pattern`, and `pr-merge` MUST pass that title as the commit subject.
`repo.pr_title_pattern` MUST be used only for `merge` and `rebase`.

#### Scenario: PR title on a squash project

- **WHEN** a skill creates a PR for SK-1, a new feature titled "Add x", with `merge_method: squash`
  and `squash_title_pattern: "{cc_type}({ID}){bang}: {title}"`
- **THEN** the PR title is `feat(SK-1): Add x`
- **AND** `pr-merge` passes `feat(SK-1): Add x` with `--subject` (GitHub) or `--squash-message` (GitLab)

### Requirement: Config readiness for Release Please

When `release.mode` is `release_please`, `sdlc_config.py ready` MUST fail when
`repo.squash_title_pattern` does not start with `{cc_type}`, and MUST fail when `repo.integration`
is `pr` and `repo.merge_method` is not `squash`. It MUST print a `WARN` line, without failing, when
`repo.pr_title_pattern` is set and `repo.merge_method` is `squash`.

#### Scenario: Non-Conventional squash pattern

- **WHEN** the config has `release.mode: release_please` and `squash_title_pattern: "[{ID}] {title}"`
- **THEN** `ready` prints `NOT_READY repo.squash_title_pattern: ...` and `RESULT NOT_READY`

#### Scenario: Merge commits under Release Please

- **WHEN** the config has `release.mode: release_please`, `integration: pr`, and `merge_method: merge`
- **THEN** `ready` prints `NOT_READY repo.merge_method: ...` and `RESULT NOT_READY`

#### Scenario: Ignored PR title pattern

- **WHEN** the config sets `pr_title_pattern` and `merge_method: squash`
- **THEN** `ready` prints `WARN repo.pr_title_pattern: ...` and still `RESULT READY`

### Requirement: Landing title lint

`output_lint.py --kind commit --landing` MUST fail a subject that is not a Conventional Commit
subject when `release.mode` is `release_please`. Without `--landing`, `--kind commit` MUST NOT check
the Conventional form.

#### Scenario: Ticket-style landing title

- **WHEN** the config has `release.mode: release_please` and the subject is `[SK-1] Add x`
- **THEN** `output_lint.py --kind commit --landing` prints an `ERROR` and `RESULT FAIL`

#### Scenario: Conventional landing title

- **WHEN** the config has `release.mode: release_please` and the subject is `feat(SK-1): Add x`
- **THEN** `output_lint.py --kind commit --landing` prints `RESULT PASS`

#### Scenario: Ticket branch commit

- **WHEN** the config has `release.mode: release_please` and a branch commit subject is `[SK-1] Add x`
- **THEN** `output_lint.py --kind commit` without `--landing` prints `RESULT PASS`
