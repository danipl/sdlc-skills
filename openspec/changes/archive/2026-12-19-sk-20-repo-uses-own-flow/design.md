# Design

## Context

See `proposal.md` for the reason. Today `doctor.py` warns that `AGENTS.md` is missing, and
`openspec context --json` reports no root. The installed skill copies in `.agents/skills/` and
`.claude/skills/` show as untracked files.

## Goals / Non-Goals

**Goals:**
- Every later subtask of epic SK-19 runs the full sdlc flow in this repository.
- `AGENTS.md` is the single source of agent rules. `CLAUDE.md` only points to it.

**Non-Goals:**
- No skill text changes. No vision document yet (SK-21 writes `docs/VISION.md` and adds the link).

## Layers

| Layer | Change |
| :--- | :--- |
| SKILL | None |
| SCRIPT | None |
| CLI | None |
| TEST | `test/python/test_check_skills.py` copies `AGENTS.md` into its temporary root, because README now links to it |
| INFRA | None (CI already runs the checks) |
| DOCS | `AGENTS.md` (new), `CLAUDE.md` (new), `openspec/` (new), `README.md` "Contributing" shortened, `.agents/sdlc.yaml` committed, `.gitignore` |

Paired files: the "Skill catalog" group (`README.md`, `skills/sdlc-config/SKILL.md`) is not touched,
because only the README "Contributing" section changes, not the skill table.

Invariants: no skill text changes, so all three invariants in `.agents/sdlc.yaml` stay true.

## File changes

| File | Change |
| :--- | :--- |
| `AGENTS.md` | New. Three-line vision, contributor rules from README "Contributing" (5 rules), the CI check commands |
| `CLAUDE.md` | New. One line: `@AGENTS.md` |
| `openspec/config.yaml`, `openspec/specs/`, `openspec/changes/archive/` | New, from `openspec init --tools claude --scope project` |
| `.agents/sdlc.yaml` | Committed. Remove the stale `openspec.enabled` comment; add `triage: { enabled: true, auto_merge: false }` |
| `.gitignore` | Add `.agents/skills/` and `.claude/skills/` |
| `README.md` | "Contributing" becomes two lines that link to `AGENTS.md` |
| `test/python/test_check_skills.py` | `setUp` also copies `AGENTS.md`, so the README link check passes in the copy |

## Design Review

N/A — repository setup and documentation only; no code path, interface, or state machine changes.

## Decisions

- **D1. `openspec init` options.** `openspec init --tools claude --scope project`. The OpenSpec skills
  go into `.agents/skills/` and `.claude/skills/`, which this change ignores. So they stay local
  installed copies, the same as the sdlc skills. Alternative: commit them. Rejected, because the
  ticket asks to ignore installed skill copies.
- **D2. OpenSpec root committed with the plan.** The root had to exist to write this plan, so the
  plan commit also adds `openspec/config.yaml` and the empty `specs/` and `changes/archive/` folders.
- **D3. Triage in shadow mode.** You chose review and triage for every subtask (epic decision 11).
  `triage.enabled: true` lets `sdlc-pr-triage` run. `auto_merge: false` keeps it in shadow mode: it
  reports a verdict and never merges. This session merges a PR only after a "would merge" verdict.
- **D4. Stacked branches.** The branches of SK-21 to SK-24 start from this branch, because they need
  the OpenSpec root. After this subtask lands, each one is moved onto the new `main`.
- **D5. Vision lines without a link.** `AGENTS.md` names the three parts now. SK-21 adds the link to
  `docs/VISION.md` when that file exists, so no link points to a missing file.

## Risks / Trade-offs

- [Rules change] `AGENTS.md` and `.agents/sdlc.yaml` are rules files (critical category
  `rules_change`). → Your acceptance of the epic proposal covers this text. Triage does not run on
  this PR, because its base commit has no committed config.
- [Ignored copies] A contributor who needs the OpenSpec skills must run `openspec init` once. →
  `AGENTS.md` says so.
