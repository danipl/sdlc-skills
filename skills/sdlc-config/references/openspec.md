# OpenSpec in the sdlc workflow

OpenSpec is a spec tool (CLI `openspec`). It keeps two things in `{{openspec.root}}/`:

- **Living specs** — `specs/<capability>/spec.md`: what the product does today.
- **Changes** — `changes/<name>/` with `proposal.md`, `specs/` (delta specs: what the change adds,
  modifies, or removes), `design.md`, and `tasks.md`. Archiving a change merges its delta specs into
  the living specs and moves the folder to `changes/archive/YYYY-MM-DD-<name>/`.

Steps: **explore → propose → apply → verify → archive**.

## Main rule

One ticket (or one subtask) = one OpenSpec change = one focused agent session = one deliverable
(one PR, or one squash commit in direct mode).
Change name: `{{openspec.change_name}}` (default `<id>-<slug>`, lowercase, e.g. `cd-5-short-game-toggle`).
Match ticket ids in change names without regard to case: active changes use `<id>-…`, archived ones
use `YYYY-MM-DD-<id>-…`.

A docs-only or tooling-only ticket (the ticket says `skip_specs: true`) still gets a change:
`proposal.md` (with `skip_specs: true` and the reason), `design.md`, and `tasks.md`, without delta
specs. `openspec validate --strict` then reports "no deltas": that error is expected; check the
project rules by hand. Archive it with `--skip-specs`.

## Read-only commands

Add `--store {{openspec.store}}` to every command when it is set.

| Command | What it tells you |
| :--- | :--- |
| `openspec context --json` | The OpenSpec root. No root → OpenSpec is off for this run |
| `openspec list --specs --json` | Living spec capabilities and requirement counts |
| `openspec show "<spec>" --type spec --json --no-scenarios` | Short view: purpose and requirement texts |
| `openspec show "<spec>" --type spec` | Full spec with scenarios |
| `openspec list --json` | Active changes |
| `openspec list --archived --json` | Archived changes |
| `openspec status --change "<name>" --json` | Which artifacts exist and are done |
| `openspec instructions <artifact> --change "<name>" --json` | Template + project rules for one artifact |
| `openspec instructions apply --change "<name>" --json` | Task progress |
| `openspec show "<name>" --type change --json --deltas-only` | Requirements an active change adds / modifies / removes |
| `openspec validate "<name>" --strict [--json]` | Whether an active change is valid |
| `openspec validate --specs` | Whether the living specs are valid |

Archived changes cannot be opened with `show`: read `changes/archive/<name>/proposal.md` and its `specs/`.

## Writing commands (only in the skill phase that owns them)

| Command | Owner |
| :--- | :--- |
| `openspec new change "<name>"` | `sdlc-ticket-kickoff` Phase 4, `sdlc-epic-delivery` Phase 3, `wild-frontend-designer` |
| edits to a change's files | kickoff, epic-delivery, `sdlc-pr-feedback`, `sdlc-manual-test` Phases 5–6 |
| `openspec archive "<name>"` | the landing step in `integration.md` |
| `openspec init` / `openspec update` | never, unless the user asks |

## Companion OpenSpec skills

`openspec init` installs `openspec-*` skills and `/opsx:*` commands in a project
(`openspec-explore`, `openspec-propose`, `openspec-apply-change`, `openspec-verify-change`,
`openspec-update-change`, `openspec-sync-specs`, `openspec-archive-change`). When they exist,
route matching SDLC phases through them for explore / propose / apply / verify / update / archive.
When a companion skill is not installed, do the same with the CLI:

- **Explore:** read living specs (`openspec list --specs`, `openspec show "<spec>" --type spec`) and
  active changes (`openspec list --json`) before brainstorming or grilling.
- **Propose:** `openspec new change "<name>"`, then for each artifact in the order `openspec status`
  reports as `ready`: `openspec instructions <artifact> --change "<name>" --json`, write it.
- **Apply:** `openspec instructions apply --change <name> --json`, then do `tasks.md` in order and
  tick each task `- [x]` after its verification passes.
- **Verify:** `openspec validate <name> --strict`, confirm every task in `tasks.md` is ticked, and
  reconcile implementation against `design.md` and delta specs.
- **Update:** edit the artifact files, then `openspec validate <name> --strict`.
- **Archive:** `openspec archive <name> --yes` (it merges delta specs), then `openspec validate --specs`.

## Project rules

`{{openspec.root}}/config.yaml` may have `context:` and `rules:` (per artifact) and `operations:`.
The CLI does not check `rules:`. The skills check them by hand ("project rules check").
If a `tasks` rule defines a layer order, use it; otherwise use the order of `{{layers}}`.
