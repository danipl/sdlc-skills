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
