---
name: sdlc-config
description: "Set up or update the per-project settings file (.agents/sdlc.yaml) that every sdlc-* skill reads: tracker (GitHub, GitLab, Jira, Linear, YouTrack, or any board), code host (GitHub or GitLab), ticket key, repo, branch and commit rules, integration mode (pull requests or direct squash to the default branch), OpenSpec, layers, commands, project rules, UI, i18n, review checks, PR triage, manual-test stack, release mode. Also runs the doctor: checks that the tools this project needs (git, Python, OpenSpec, gh / glab, the tracker's CLI or MCP server, the build toolchain, Docker) are installed and logged in, and gives the exact install and login commands. Use when the user says 'set up sdlc for this project', 'configure sdlc', 'init sdlc config', 'check my sdlc setup', 'sdlc doctor', '/sdlc-config', or when another sdlc-* skill finds no sdlc.yaml or a missing tool. Also holds the shared references (Step 0, tracker contract and adapters, code host, integration, Decision Brief, AI Agent Prompt, OpenSpec guide, output standard) the other sdlc skills load."
user-invocable: true
---

# SDLC Config — project setup for the sdlc skills

Part: Define · Guards: `config.write` · [Principles](../sdlc-config/references/principles.md)

> **Output standard (mandatory):** every output follows
> [`references/output-standard.md`](references/output-standard.md); lint written files with
> `scripts/output_lint.py`.

The `sdlc-*` skills are a generic, OpenSpec-based SDLC (idea → ticket → plan → code → test → review →
release). They know nothing about a specific project. Each repository describes itself once in
**`.agents/sdlc.yaml`**. This skill writes that file.

## Skill family

| Skill | Job |
| :--- | :--- |
| `sdlc-grill` | Stress-test an idea or plan, one question at a time → Decision Record |
| `sdlc-ticket-create` | Create tickets / epics / subtasks with a standard structure |
| `sdlc-ticket-audit` | Check a ticket before work: keep / update / close, right size |
| `sdlc-ticket-kickoff` | Branch, OpenSpec change, approval, implementation, landing |
| `sdlc-epic-delivery` | A whole epic: analyze, propose every subtask, apply in waves, land each |
| `sdlc-manual-test` | Guided hands-on test of a branch before landing |
| `sdlc-pr-review` | Strict review of a branch or PR, verdict, close-out |
| `sdlc-pr-triage` | After review and CI: can the PR merge without a human, or what must a human check |
| `sdlc-pr-feedback` | Evaluate review comments, update the plan, fix |
| `sdlc-release` | Semver bump, changelog, tag, GitHub release |
| `wild-frontend-designer` | Live screen-by-screen UI polish session, ending in one ticket |

## Shared references (other skills load these)

All paths are relative to this skill's folder (`../sdlc-config/` from any other sdlc skill).

| File | Content |
| :--- | :--- |
| `references/step0.md` | Step 0 that every sdlc skill runs first |
| `references/sdlc.template.yaml` | Full config schema with defaults and comments |
| `references/tracker-contract.md` | The tracker operations every adapter provides, ids, stages |
| `references/tracker-github.md` | GitHub Issues adapter (`gh`, sub-issues, labels / Projects) |
| `references/tracker-gitlab.md` | GitLab Issues adapter (`glab`, labels, epics) |
| `references/tracker-jira.md` | Jira adapter (Atlassian Rovo MCP → `acli` → REST) |
| `references/tracker-linear.md` | Linear adapter (MCP → GraphQL) |
| `references/tracker-youtrack.md` | YouTrack adapter (MCP → mcporter → REST) |
| `references/tracker-custom.md` | Any other board: commands written in the config |
| `references/code-host.md` | Pull requests / merge requests, CI, releases on GitHub (`gh`) or GitLab (`glab`) |
| `references/integration.md` | How work lands: `pr` mode and `direct` mode (squash to the default branch) |
| `references/decision-brief.md` | How to ask the user a decision |
| `references/design-review.md` | Design Review in `design.md`: code paths, state machines, interfaces, SOLID, reuse, blast radius; the approval feedback loop |
| `references/autonomy.md` | Auto mode, gates, and critical decisions |
| `../sdlc-pr-triage/references/triage-ci.md` | How to connect PR triage to any CI system and code host |
| `references/research-gate.md` | When kickoff, audit, and epic delivery reuse, run, ask for, or skip `sdlc-ticket-research` |
| `references/ai-agent-prompt.md` | AI Agent Prompt format for tickets and reviews |
| `references/openspec.md` | OpenSpec commands and ownership rules |
| `references/output-standard.md` | Output standard for every report, artifact, and commit: skeleton, style, no AI slop, feedback rules |
| `examples/*.yaml` | Filled examples |
| `scripts/sdlc_config.py` | Reads the config for scripts (`path`, `check`, `get <key>`) and runs the configuration gate (`ready --skill <name>`) |
| `scripts/doctor.py` | Checks the tools this project needs; prints install and login commands; installs nothing |
| `scripts/output_lint.py` | Lints a report, artifact, or commit message against the output standard |
| `scripts/design_check.py` | Checks the Design Review in `design.md` and its summary in the kickoff report |

---

## When another skill sent the user here

Every other sdlc skill starts with the configuration gate (Step 0, section 0.1). When the gate says
`NOT_READY`, that skill stops and hands off here with the list of missing keys and the user's original
request.

1. File missing → run the **setup workflow**. File present → run the **update workflow** for the
   listed keys only; do not re-ask settled keys.
2. After writing, run `python3 -I <config>/scripts/sdlc_config.py ready --skill <calling skill>`.
   Repeat until it prints `RESULT READY`.
3. Hand back: end the report with `**Next step:** continuing with "<original request>" in
   <calling skill>.` and start that skill with the original request. Do not ask the user to repeat it.

## Setup workflow

Read-only until the user approves the file. Writing `.agents/sdlc.yaml` or `AGENTS.md` is gate
`config.write`: it always asks, even in auto mode (the config is the user's consent).

### 1. Detect

Run from the repository root and collect evidence:

| Value | How to detect |
| :--- | :--- |
| `repo.slug`, `repo.host` | `git remote get-url origin` (`github.com` → `github`, a GitLab host → `gitlab`, else `other`) |
| `repo.default_branch` | `git symbolic-ref refs/remotes/origin/HEAD` (fallback `main`) |
| `repo.integration` | Merged PRs exist (code host `merged-prs`) → `pr`; squash commits like `feat(KEY-1): …` straight on the default branch and no PRs → `direct`; `AGENTS.md` git workflow section wins |
| branch / commit patterns | `git branch -a` and `git log --oneline -50` (look for `type/key-123-…`, `[KEY-123] …`, `feat(KEY-123): …`) |
| `tracker.*` | Evidence only — the user always confirms (section 2) |
| `openspec.*` | `openspec context --json`; read `openspec/config.yaml` |
| `layers` | top-level folders and `openspec/config.yaml` task order |
| `commands.*` | `Makefile` targets, `package.json` scripts, `Cargo.toml`, `go.mod`, `pyproject.toml`, CI workflows |
| `delegates` | `.claude/agents/*.md` |
| `rules.*` | The root and nested `AGENTS.md` files (the single rules source; see Step 0, section 0.6) and `openspec/config.yaml` `context:`; files that mirror each other (`paired_files`); "separate commits" rules (`commit_groups`) |
| Agent files | `AGENTS.md` exists; each provider file present (`CLAUDE.md`, `GEMINI.md`, `.github/copilot-instructions.md`, `.cursor/rules/*`, `.windsurfrules`, `.clinerules`) only points to it (import, symlink, or one line). Note any provider file with its own rules |
| `ui.*`, `i18n.*` | app folder, theme / components folders, i18n dictionary, `openspec/specs/*design*` |
| `manual_test.*` | `docker-compose.yml`, `.env.example`, `Makefile` run targets, DEVELOPMENT/CONTRIBUTING docs, health endpoints |
| `release.*` | `.github/workflows/*` (Release Please, `workflow_dispatch` + tag), existing tags (`git tag -l`) |
| `communication.standard` | a "Communication Standard" section in `AGENTS.md` |

### 2. Tracker: collect evidence, then ask (always)

The tracker cannot be detected for sure: a GitHub repository may keep its tickets in Jira, Linear,
or somewhere else. So collect evidence, then **always ask the user to confirm**.

**Evidence** (read-only, a few seconds each):

| Signal | Points to |
| :--- | :--- |
| MCP servers the harness has loaded: `atlassian` / `jira`, `linear`, `youtrack`, `gitlab`, `github` | that tracker (a loaded server also means the agent can reach it) |
| Links in `README.md`, `AGENTS.md`, `CONTRIBUTING.md`, PR templates: `*.atlassian.net/browse/`, `linear.app/`, `*.youtrack.cloud/`, `/-/issues/`, `github.com/<slug>/issues`, `dev.azure.com/…/_workitems`, `app.shortcut.com` | that tracker |
| Ticket keys in branches and commits: one `[A-Z]+-[0-9]+` key (`PROJ-12`) | Jira, Linear, or YouTrack (number-only `#12` → GitHub / GitLab Issues) |
| `gh issue list --repo <slug> --limit 5` / `glab issue list --limit 5` returns issues | GitHub / GitLab Issues are in use |
| Logged-in CLIs: `acli jira auth status`, `glab auth status`, `gh auth status` | which tools work here |
| CI or bot config: Jira / Linear GitHub app, `jira` in workflows | that tracker |

**Ask** (one question, options ordered by evidence, the best one first and marked `(Recommended)`):

> Where do this project's tickets live? I found: <evidence, one line each>.
> 1. Jira (Recommended — <reason>) · 2. GitHub Issues · 3. Linear · 4. GitLab Issues · 5. YouTrack ·
> 6. Something else (I will ask how to reach it) · 7. No tracker

Keep only the options the evidence supports, plus "Something else" and "No tracker" (a question tool
allows at most 4 options: then pick the top 3 + "Something else"; the user can still type any name).

**Then fill the tracker section** for the answer, asking only what you could not read:

| Tracker | Read from the tool | Ask when unknown |
| :--- | :--- | :--- |
| `github` | labels (`gh label list`), sub-issues enabled, Projects v2 (`gh project list`) | stage mode (labels / project), prefix to write ids with |
| `gitlab` | labels (`glab label list`), scoped `workflow::` labels, group epics | prefix, `use_epics` |
| `jira` | site and project from links; issue types (`listJiraProjectIssueTypesMetadata`); statuses (`listJiraStatuses`, one ticket's `listJiraIssueTransitions`); required fields | which status is each stage; how to close "won't do" |
| `linear` | teams (`list_teams`), states (`list_issue_statuses`), labels | team, epic mode (parent issue / project) |
| `youtrack` | projects, custom fields, stage values | base URL, MCP server name |
| `custom` | the tool's `--help` or MCP tool list | how they reach the board; then propose one line per operation (`tracker-custom.md`) |

If the chosen tracker has no working tool yet (no MCP server, CLI not logged in, no token), say what
to install or log in to, and offer to write the config anyway.

### 3. Agent files

`AGENTS.md` is the reference; the provider files point to it. From the "Agent files" evidence:

| Finding | What to propose (only with the user's yes) |
| :--- | :--- |
| No `AGENTS.md`, rules live in `CLAUDE.md` (or another provider file) | Move the rules to a new `AGENTS.md`; make the provider file a pointer (`@AGENTS.md` for Claude Code, one line for the others) |
| A provider file has rules that `AGENTS.md` lacks | Move those rules into `AGENTS.md`; keep only the pointer |
| A provider file is missing for a tool the team uses | Add the pointer file |
| Everything points to `AGENTS.md` | Nothing; report `OK` |

Show the exact diff before writing. Never delete a rule: move it.

### 4. Ask only what else you could not detect

One question at a time, each with `**Recommendation:**`. Typical open items: integration mode, ADR
location, release mode, and **autonomy**: auto mode on or off, gates that should always ask, and
project-specific critical decisions (`critical_extra`, often taken from the invariants in `AGENTS.md`).

### 5. Propose

Show the full YAML (start from `references/sdlc.template.yaml`; drop sections that stay at defaults)
and a short table: key, value, evidence. End with `**Recommendation:** write it — <reason>`.

### 6. Write and check

After approval: write `.agents/sdlc.yaml`. Then check it:

```bash
python3 -I ../sdlc-config/scripts/sdlc_config.py ready
```

It must print `RESULT READY` (fix and write again until it does).

(Run it from the repository root with the real path of this skill's `scripts/` folder.)
Run one read-only tracker call (`read` the newest ticket) to prove the tracker settings work.
Then run the doctor (next section). Do not commit unless the user asks.

### 7. Report

```markdown
# SDLC Config: <project name>

> **TL;DR** — DONE: wrote `.agents/sdlc.yaml` (<tracker type>, key `<prefix>`, integration `<mode>`). **You need to:** <commit it | nothing>.

| Area | Value | Checked |
| :--- | :--- | :--- |
| Tracker | `<type>` `<project / team / repo>` | read <ID>: OK · search: OK |
| Code host | `<host>` `<slug>` | `<cli> auth status`: OK |
| Agent rules | `AGENTS.md` (+ <n> nested) | provider files point to it: OK / drift in <file> |
| Repo | `<slug>` → `<default branch>`, integration `<pr / direct>` | |
| OpenSpec | root `<root>` / disabled | `openspec context`: OK |
| Commands | format / lint / typecheck / test | |
| Manual test | <services or start command> | |
| Release | <mode> | |
| Tools | doctor: <n> OK, <m> to fix | `doctor.py`: READY / AGENT_CHECK / INCOMPLETE |

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| <one line each; with none, write only `N/A — no decisions` under the heading> | <You / Agent / Agent (auto) / Deferred> | <file or section> |

**Next step:** <e.g. "say 'audit CD-12' or 'let's do CD-12'">.
```

## Doctor — check and install the tooling

Runs at the end of setup, when the user says "check my sdlc setup" / "sdlc doctor", and when another
skill hits a missing or logged-out tool (Step 0 sends it here).

1. **Check (read-only):**
   ```bash
   python3 -I <config>/scripts/doctor.py
   ```
   It works out what this project needs from `.agents/sdlc.yaml` and checks each tool:

   | Area | Checked when | What |
   | :--- | :--- | :--- |
   | Core | always | `git`, Python 3.9+, a YAML parser, `sdlc.yaml` parses, `AGENTS.md` exists |
   | OpenSpec | `openspec.enabled` | Node.js 20.19+, `openspec` CLI, an OpenSpec root in the repo |
   | Code host | `repo.host` | `gh` / `glab` installed and `auth status` OK |
   | Tracker | `tracker.type` | the CLI and its login, or the token variables; MCP servers are `AGENT` rows |
   | Release | `release.mode` | `gh` for Release Please |
   | Toolchain | `commands.toolchain` | each command runs |
   | Local stack | `manual_test` | `curl`, `lsof`, Docker daemon running, `.env` present |
   | PR triage | `triage.enabled` | valid path regexes; each `signal_commands` file on the default branch; on `github` / `gitlab`: the `sdlc/triage` status is required (after auto merge is on), "merge when checks pass" is on; `NOT CHECKED` when the token cannot read a setting or the host is `other` |

2. **Confirm the `AGENT` rows yourself.** The script cannot see the agent's MCP servers. Check your
   own tool list: is the tracker's MCP server (for example `atlassian`, `linear`) loaded and
   authorized? If it needs authorization, tell the user how to authorize it in their agent; never
   ask for a token in the chat.
3. **Report** (output standard, title `# SDLC Doctor: <project>`): one row per tool with status and
   the fix, grouped as "Install", "Log in", "Start", "Nothing to do".
4. **Install only with a yes, one tool at a time.** Installing downloads and runs software, so for each
   `MISSING` / `OLD` tool show the exact command from the doctor (for this operating system) and ask.
   Installs are never passed by auto mode (critical: `foreign_work` — the machine is not this
   session's work). Prefer the system package manager (`brew`, `apt`, `winget`) and the official
   source the doctor names. After each install, run the doctor again.
5. **Logins and secrets are the user's.** For `NOT_LOGGED_IN`, give the login command
   (`gh auth login`, `glab auth login`, `acli jira auth login --web`) for the user to run in their own
   terminal. Never type a password or token, never put one in a file, and never echo one. For token
   variables, name the variable and where to create the token; the user sets it.
6. **Start, do not install, for `NOT_RUNNING`** (for example Docker Desktop): tell the user, or start
   it only with a yes.

## PR triage setup

When the user says "set up PR triage", "turn on triage auto merge", or `sdlc-pr-triage` finds
`triage.enabled` missing. This workflow writes **only** the `triage` section of `.agents/sdlc.yaml`:
the one configuration that local runs and CI runs both read. It writes no CI pipeline files, and it
never changes host settings, identities, or secrets, even in auto mode.

1. **Check the base.** With `repo.host` `github` or `gitlab`, triage needs `repo.integration: pr`.
   With `other` (Bitbucket, Azure Repos, Gitea, …), say in one line that the CI stage must write a
   PR context file and run the action list (`sdlc-pr-triage` guide, section 5).
2. **Detect** and propose values instead of the generic defaults (they are added to the built-in
   defaults, which always stay):

   | Key | How to detect |
   | :--- | :--- |
   | `triage.paths.security` | folders and files named `auth`, `session`, `permission`, `policy`, `acl`, `rbac`; code owner entries owned by a security team |
   | `triage.paths.migrations` | folders named `migrations`, `migrate`, `db/migrate`, `alembic`, `prisma/migrations` |
   | `triage.paths.public_api` | `openapi.*`, `swagger.*`, `*.proto`, `*.graphql`, the `main` / `exports` entry of `package.json`, a Go `pkg/` folder |
   | `triage.paths.infra` | `Dockerfile*`, `docker-compose*`, `*.tf`, `helm/`, `k8s/`, `deploy/` |
   | `triage.paths.ci_config` | scripts the pipelines call, outside the common CI files |
   | `triage.paths.business_critical` | not detectable for sure: propose folders named `billing`, `payment`, `pricing`, `invoice`, and ask |
   | `triage.reviewers` | the code owners file, for the detected paths |
   | `triage.max_files`, `max_lines` | the median size of the last 30 merged PRs (code host `merged-prs`), rounded up; otherwise 20 and 400 |

3. **Ask only what you could not detect:** the business rules (one testable sentence each), the
   account name of the triage identity (`triage.identities`), and the names of the CI jobs that run
   triage (`triage.ignore_checks`).
4. **Propose** the full `triage` section with `enabled: true` and `auto_merge: false` (shadow mode).
   Auto merge is never turned on in the first setup. Gate `config.write`.
5. **Write**, then run `sdlc_config.py ready --skill sdlc-pr-triage` until it prints `RESULT READY`.
6. **Point to the CI guide**,
   [`../sdlc-pr-triage/references/triage-ci.md`](../sdlc-pr-triage/references/triage-ci.md), and
   print its host checklist (section 7) with this repository's names. The user creates the identity,
   stores its token, and changes the merge rules.
7. **Run the doctor.** Its `triage` rows show what is done and what is `NOT CHECKED`.

**Turning on auto merge later** ("turn on triage auto merge"): run the doctor; every triage row must be
`OK`, or the user confirms it by hand. Show the shadow-mode results when the user has them (PRs
triaged, "would merge" verdicts, and misses: a "would merge" PR where a human still asked for
changes). Ask with a Decision Brief, category `rules_change`, which stops even in auto mode. After the
yes, write `auto_merge: true` on a branch and open a PR: that PR changes `.agents/sdlc.yaml`, so the
triage sends it to a human.

## Update workflow

When the file exists and the user wants a change, or the configuration gate of another skill listed
missing keys: show the diff of the keys to change, wait for approval, write, and run the step 6 checks
again (`ready`, with `--skill <calling skill>` when another skill sent the user here).
