# epic-delivery Specification

## Purpose

TBD - created by archiving change sk-37-fresh-workers-gate-skip. Update Purpose after archive.

## Requirements

### Requirement: Each subtask runs in a fresh worker

When the harness offers workers (sub-agents or separate sessions), `sdlc-epic-delivery` SHALL apply
every subtask in a fresh worker, also when subtasks run one after another. The worker SHALL return a
short report with the branch, the commits, the gate result with its tree SHA, the deviations from
`design.md`, and the open points. The main session SHALL keep only these reports. When the harness
offers no workers, the main session SHALL apply the subtasks itself.

#### Scenario: Sequential subtasks with workers available

- **WHEN** an epic has 3 subtasks that run one after another and the harness offers sub-agents
- **THEN** 3 workers run, one per subtask, and the main session reads only their 3 reports

#### Scenario: No workers

- **WHEN** the harness offers no sub-agents and no separate sessions
- **THEN** the main session applies the subtasks one after another

### Requirement: The epic report counts workers and gate runs

The epic report SHALL give the number of workers that ran and the number of verification gate runs,
split into run and skipped.

#### Scenario: Report facts

- **WHEN** an epic run ends after 3 workers and 7 gate runs, 2 of them skipped
- **THEN** the report facts table shows `Workers` 3 and `Gate runs` 5 run, 2 skipped

### Requirement: One epic branch and one epic PR in pr mode

When `{{repo.integration}}` is `pr`, `sdlc-epic-delivery` SHALL create one epic branch from the
default branch, land every subtask on it as one squash commit after an automatic review of the
subtask branch and the verification gate, and open exactly one PR from the epic branch to the
default branch after the last subtask. It SHALL NOT open a PR per subtask. When
`{{repo.integration}}` is `direct`, it SHALL land each subtask on the default branch as before.

#### Scenario: Epic with three subtasks in pr mode

- **WHEN** an epic with 3 subtasks runs with `pr` integration
- **THEN** the epic branch holds 3 squash commits, one per subtask, and exactly 1 PR targets the default branch

#### Scenario: Direct mode

- **WHEN** an epic runs with `direct` integration
- **THEN** no epic branch is created and each subtask is squash-committed onto the default branch

### Requirement: One triage per epic

`sdlc-pr-triage` SHALL run once per epic, on the epic PR. Subtasks SHALL get the automatic review and
the verification gate, but no triage and no human merge stop. The merge of the epic PR SHALL still go
through gate `triage.merge`, and the user SHALL decide when the verdict is `HUMAN_REVIEW`.

#### Scenario: Triage asks for a human

- **WHEN** the epic PR triage gives `HUMAN_REVIEW`
- **THEN** the run stops once for the user, and no subtask PR exists to triage

### Requirement: Epic PR body and merge

The epic PR body SHALL use the default PR body sections, with one short part per subtask, and SHALL
pass `output_lint.py --kind pr`. The epic PR SHALL be merged with `rebase` when the host allows it
and the epic branch has no merge commit, otherwise with `{{repo.merge_method}}`. Every subtask ticket and the epic SHALL close when the epic
PR merges.

#### Scenario: Merge keeps one commit per subtask

- **WHEN** the epic PR with 3 subtask commits merges on a host that allows rebase merges
- **THEN** the default branch gets 3 commits, and the 3 subtask tickets and the epic are closed

### Requirement: Resume finds the epic branch

Phase 0 SHALL detect the epic branch, the subtasks that already landed on it, and an open epic PR,
and SHALL continue with the first subtask that has not landed on the epic branch.

#### Scenario: Run stopped after two subtasks

- **WHEN** a run stopped after 2 of 3 subtasks landed on the epic branch
- **THEN** the next run skips those 2 and applies the third on top of the epic branch
