# verification-gate Specification

## Purpose

TBD - created by archiving change sk-37-fresh-workers-gate-skip. Update Purpose after archive.

## Requirements

### Requirement: Skip the gate for a tree that already passed

After every command of the verification gate passes on a clean worktree, the skill SHALL append the
tree SHA (`git rev-parse HEAD^{tree}`) to `$SCRATCH/gate-passed.txt`. Before it runs the gate, the
skill SHALL skip it only when the worktree is clean and its tree SHA is in that file, and SHALL write
one line that names the skipped tree. Any other tree SHA, or a worktree with changes, SHALL run the
gate.

#### Scenario: Same tree after a commit message change

- **WHEN** the gate passed on tree `a1b2c3` and the branch is amended with a new message only
- **THEN** the tree SHA is still `a1b2c3`, so the gate is skipped with the line `Gate: skipped — tree a1b2c3 passed`

#### Scenario: Rebase changes the tree

- **WHEN** a rebase onto a moved default branch changes the tree SHA
- **THEN** the gate runs

#### Scenario: Uncommitted changes

- **WHEN** the worktree has uncommitted changes
- **THEN** the gate runs, whatever the tree SHA of `HEAD` is
