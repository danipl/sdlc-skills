# todo-cli Specification

## Purpose

Defines the command-line interface and JSON persistence behavior for `tiny-todo-cli`, keeping the project free of external runtime dependencies.

## Requirements

### Requirement: Add and list tasks

The CLI SHALL allow users to add a task with a non-empty title via `add <title>` and display all stored tasks via `list`.

#### Scenario: Add a new task

- **WHEN** the user runs `node src/cli.js add "Buy milk"`
- **THEN** the task is persisted to the JSON store with a sequential numeric id and `done: false`

#### Scenario: List tasks when empty

- **WHEN** the user runs `node src/cli.js list` with no tasks stored
- **THEN** the CLI prints `No tasks.` and exits with status 0

### Requirement: Complete and remove tasks

The CLI SHALL mark an existing task complete via `done <id>` and delete an existing task via `rm <id>`, exiting non-zero on unknown ids.

#### Scenario: Complete an existing task

- **WHEN** the user runs `node src/cli.js done 1` for an existing task
- **THEN** task `#1` is saved with `done: true` and `list` shows `[x] #1`

#### Scenario: Remove an existing task

- **WHEN** the user runs `node src/cli.js rm 1` for an existing task
- **THEN** task `#1` is removed from the JSON store
