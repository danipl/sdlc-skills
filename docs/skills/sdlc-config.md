# `sdlc-config`

Project setup, configuration updates, tool readiness doctor, and PR triage configuration. Holds the shared references and scripts used by every other `sdlc-*` skill.

| Field | Value |
| :--- | :--- |
| **Part** | Define |
| **Guards** | `config.write` (always asks, even in auto mode) |
| **Triggers** | `set up sdlc`, `configure sdlc`, `init sdlc config`, `sdlc doctor`, `/sdlc-config`, `NOT_READY` handoff |
| **Source** | [`SKILL.md`](../../skills/sdlc-config/SKILL.md) · [`setup-and-doctor.md`](../../skills/sdlc-config/references/setup-and-doctor.md) |

## Goals delivered

```text
Goals delivered by sdlc-config:
- Detect repository facts automatically (host, slug, default branch, integration mode, patterns, OpenSpec, layers, commands, rules, UI, i18n, manual_test, release).
- Confirm the issue tracker with evidence collected from MCP servers, docs, git log, and CLIs before writing config.
- Keep AGENTS.md as the single source of project rules and flag rule drift in provider files (CLAUDE.md, GEMINI.md, etc.).
- Write or update .agents/sdlc.yaml only after explicit user approval (gate config.write).
- Verify readiness with sdlc_config.py ready [--skill <calling>] and resume the calling skill automatically on NOT_READY handoff.
- Run a read-only environment audit (doctor.py) reporting missing tools, auth state, and running services without installing or handling secrets.
- Configure the triage section of .agents/sdlc.yaml in shadow mode (enabled: true, auto_merge: false) with detected risky paths and reviewer config.
```

## Structured output

### Setup / Update report

```markdown
# SDLC Config: <project name>

> **TL;DR** — DONE: <what was written or updated, one sentence>. **You need to:** <one action, or "nothing">.

| Field | Value |
| :--- | :--- |
| **Tracker** | <type, key prefix, stage mode> |
| **Code host** | <host, slug> |
| **Agent rules** | `AGENTS.md` (source of truth; drift status) |
| **Repo** | <default branch, integration mode, branch/commit patterns> |
| **OpenSpec** | <enabled, root> |
| **Commands** | <lint, typecheck, test, toolchain> |
| **Manual test** | <stack setup summary> |
| **Release** | <enabled, mode, tag prefix> |
| **Tools** | <doctor summary> |

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| <one line each; with none, write only `N/A — no decisions`> | <You / Agent / Agent (auto) / Deferred> | <file or section> |

**Next step:** <exact next action>.
```

### Doctor report

```markdown
# SDLC Doctor: <project>

> **TL;DR** — <DONE | NEEDS YOUR DECISION | BLOCKED>: <summary of tool readiness>. **You need to:** <one action, or "nothing">.

| Status group | Tool | State | Action / Command |
| :--- | :--- | :--- | :--- |
| Install | <tool> | MISSING | `<exact install command>` |
| Log in | <tool> | UNAUTHENTICATED | `<exact login command or env var name>` |
| Start | <service> | NOT_RUNNING | `<start command or user action>` |
| Nothing to do | <tool> | OK | — |

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| <one line each; with none, write only `N/A — no decisions`> | <You / Agent / Agent (auto) / Deferred> | <file or section> |

**Next step:** <exact next action>.
```

### Primary artifact (`.agents/sdlc.yaml`)

Full schema and defaults live in [`sdlc.template.yaml`](../../skills/sdlc-config/references/sdlc.template.yaml). Key top-level sections:

```yaml
version: 1
project:       # name, summary, roles, artifact_language
repo:          # host, slug, default_branch, integration, epic_delivery, branch/commit/PR patterns
tracker:       # type, key_prefix, issue_url, keep_unassigned, host-specific block
adr:           # location, path
openspec:      # enabled, root
layers:        # ordered list of { code, desc, paths }
commands:      # lint, typecheck, test, toolchain
rules:         # invariants, paired_files, commit_groups, data_model, ui, grill_branches
ui:            # enabled, screens, breakpoints, theme/component paths, style_rules
i18n:          # enabled, rule, locale_file, locales
review:        # static_checks, blockers, critical_areas, ci_quota_fallback
manual_test:   # local services, health URLs, seed, tips, forbidden_commands
research:      # mode (ask | always | never), dir
triage:        # enabled, auto_merge (false = shadow mode), paths, reviewers, limits
release:       # enabled, tag_prefix, mode, workflow, changelog_sections
autonomy:      # auto_mode, gates, critical_extra
communication: # standard, channels, diagram
```

## Workflow & gates

- **Setup / Update:** detect from repo -> confirm tracker -> check `AGENTS.md` -> ask remaining unknowns one at a time -> show full YAML/diff (`config.write` gate) -> write -> verify `sdlc_config.py ready` -> run Doctor.
- **Doctor:** run `scripts/doctor.py`, confirm `AGENT` MCP rows, group results into Install / Log in / Start / Nothing to do. Installs require explicit yes one tool at a time (`foreign_work`).
- **PR triage setup:** requires `pr` integration (or CI context file for `other`); writes only `triage` in shadow mode; turning on `auto_merge: true` later goes through its own PR (`rules_change`).

## Shared scripts

- `scripts/sdlc_config.py` (`path`, `check`, `get`, `ready --skill <name>`)
- `scripts/doctor.py`
- `scripts/output_lint.py`
- `scripts/design_check.py`
- `scripts/paired_files.py`
