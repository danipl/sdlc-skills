<div align="center">

<a href="#quick-start">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset=".github/assets/banner-dark.svg">
    <img alt="sdlc-skills: the software development lifecycle for AI coding agents. Idea, Ticket, Plan, Code, Test, Review, Release." src=".github/assets/banner-light.svg" width="100%">
  </picture>
</a>

**From idea to release: one process for every AI coding agent session.**

[![Checks](https://github.com/danipl/sdlc-skills/actions/workflows/checks.yml/badge.svg)](https://github.com/danipl/sdlc-skills/actions/workflows/checks.yml)
[![Release](https://img.shields.io/github/v/release/danipl/sdlc-skills?sort=semver)](https://github.com/danipl/sdlc-skills/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Skills](https://img.shields.io/badge/skills-11-8250df.svg)](#skills)
[![GitHub stars](https://img.shields.io/github/stars/danipl/sdlc-skills?style=flat&logo=github)](https://github.com/danipl/sdlc-skills/stargazers)
<br>
[![Claude Code](https://img.shields.io/badge/Claude_Code-ready-d97757?logo=claude&logoColor=white)](#supported-tools)
[![Codex](https://img.shields.io/badge/Codex-ready-000000?logo=openai&logoColor=white)](#supported-tools)
[![OpenCode](https://img.shields.io/badge/OpenCode-ready-2f81f7)](#supported-tools)
[![OpenSpec](https://img.shields.io/badge/plans-OpenSpec-3fb950)](https://github.com/Fission-AI/OpenSpec)

[Quick start](#quick-start) ·
[Skills](#skills) ·
[Configuration](#configuration) ·
[Auto mode](#auto-mode-and-critical-decisions) ·
[Contributing](#contributing)

</div>

---

Agent skills that run the software development lifecycle for AI coding agents: from an idea to a
ticket, a reviewed plan, working code, a manual test, a review, and a release. Every step follows
the same rules, asks you at the same points, and writes its results in the same format.

The skills work with Claude Code, Codex, OpenCode, and other agents that load skills from a
`SKILL.md` folder. They know nothing about your project until you describe it once in
`.agents/sdlc.yaml`.

```mermaid
flowchart LR
    A[Idea] -->|sdlc-grill| B[Decision Record]
    B -->|sdlc-ticket-create| C[Ticket]
    C -->|sdlc-ticket-audit| C
    C -->|sdlc-ticket-kickoff| D[OpenSpec plan]
    D -->|you approve| E[Code on a branch]
    E -->|sdlc-manual-test| F[Tested branch]
    F -->|sdlc-pr-review / sdlc-pr-feedback| G[Landed on main]
    G -->|sdlc-release| H[Release]
```

## Why

AI agents write code fast, but each session invents its own process: it skips the plan, forgets a
project rule, reports success without running anything, or pushes when you wanted to look first.
These skills give every session the same process:

- **Plan before code.** Each ticket gets an [OpenSpec](https://github.com/Fission-AI/OpenSpec) change
  (proposal, spec deltas, design, tasks) that is validated and approved before any code is written.
  The plan lives in files, so a new session or another model continues where the last one stopped.
- **Your rules, checked.** Project invariants, files that must change together, and UI rules come
  from your `AGENTS.md` and `sdlc.yaml`, and the review skill treats a broken rule as a blocker.
- **You decide what matters.** Auto mode lets the agent pass routine approvals on its own. Critical
  decisions (scope, security, data loss, breaking changes, releases) always stop and ask.
- **Readable output.** One report format for every skill, written in plain English for non-native
  readers, with a linter that rejects filler words, unverified claims, and missing next steps.

## Skills

| Skill | Use it to | Say for example |
| :--- | :--- | :--- |
| `sdlc-config` | Describe your project once in `.agents/sdlc.yaml` | "set up sdlc for this project" |
| `sdlc-grill` | Stress-test an idea, one question at a time, until every decision is made | "grill this idea" |
| `sdlc-ticket-create` | Create a ticket, or an epic with subtasks, in a standard structure | "create a ticket for …" |
| `sdlc-ticket-audit` | Check a ticket before work: keep, update, or close; one ticket or an epic | "audit PROJ-12" |
| `sdlc-ticket-kickoff` | Branch, plan, approval, implementation, and landing of one ticket | "let's do PROJ-12" |
| `sdlc-epic-delivery` | Deliver a whole epic: plan every subtask, then build them in waves | "deliver epic PROJ-10" |
| `sdlc-manual-test` | Walk through a hands-on test of a branch, one check at a time | "manual test PROJ-12" |
| `sdlc-pr-review` | Review a branch or pull request against the plan and the rules, then land it | "review the PR for PROJ-12" |
| `sdlc-pr-feedback` | Judge each review comment (accept, reject, partial, defer), then fix | "address the review" |
| `sdlc-release` | Bump the version, write the changelog, tag, and publish | "cut a release" |
| `wild-frontend-designer` | Polish the UI live, screen by screen, ending in one ticket | "visual review" |

## Quick start

**1. Install the skills.** Clone the repository and link every skill folder into the folder your
agent reads. Keep all folders together: the skills share files through `sdlc-config`.

```bash
git clone https://github.com/danipl/sdlc-skills.git ~/sdlc-skills
```

For every project, in the global folder (`~/.claude/skills` for Claude Code, `~/.agents/skills`
for agents that read it):

```bash
mkdir -p ~/.claude/skills && for s in ~/sdlc-skills/skills/*/; do ln -sfn "$s" ~/.claude/skills/"$(basename "$s")"; done
```

Or for one project only, in its `.claude/skills/` or `.agents/skills/` folder.

**2. Configure the project.** Open your agent in the project and say:

```text
set up sdlc for this project
```

`sdlc-config` reads the repository (remote, branches, commits, `AGENTS.md`, build files, CI, local
stack), asks only what it cannot detect, shows the full `.agents/sdlc.yaml`, and writes it after you
approve. It then runs the doctor: a read-only check of the tools this project needs (`gh` or `glab`,
the `openspec` CLI, your tracker's CLI or MCP server, your build tools, Docker), with the exact
install and login command for each missing one. It installs nothing without your yes. Run it again at
any time with "check my sdlc setup".

**3. Work on a ticket.**

```text
let's do PROJ-12
```

Every skill first checks that `.agents/sdlc.yaml` is complete for what it needs. If it is not, the
skill stops, runs `sdlc-config` to fill the gap, and then continues with your request.

The kickoff skill creates the branch, checks the ticket against the code, writes and validates the
OpenSpec plan, and stops for your approval. Say `Proceed PROJ-12` to build it.

## Requirements

| Tool | Needed for |
| :--- | :--- |
| `git` | every skill |
| Python 3.9 or later | the helper scripts (standard library only) |
| PyYAML, Ruby, or `yq` | reading `sdlc.yaml` from scripts (macOS ships Ruby) |
| [`openspec`](https://github.com/Fission-AI/OpenSpec) CLI | plans, specs, and archives (the skills still run without it, with plans in plain files) |
| `gh` or `glab` | pull requests, CI, and releases on GitHub or GitLab |
| Your tracker's MCP server or CLI | tickets (see the table below) |

## Supported tools

| Area | Supported |
| :--- | :--- |
| **Trackers** | GitHub Issues, GitLab Issues, Jira (Atlassian MCP, `acli`, REST), Linear (MCP, GraphQL), YouTrack (MCP, REST), or any other board through `custom` commands in the config. A project can also run without a tracker |
| **Code hosts** | GitHub (`gh`), GitLab (`glab`). Other hosts work with direct integration |
| **Integration** | `pr`: push the branch, open a pull request, merge after review. `direct`: no pull requests; the branch is squash-committed onto the default branch |
| **Releases** | git tag + GitHub or GitLab release, Release Please, or a release workflow |
| **Local stack** | any services with build, start, health check, and restart when their code changes; or one command such as `docker compose up -d` |

## Configuration

Everything project-specific lives in `.agents/sdlc.yaml`. The main sections:

| Section | What it holds |
| :--- | :--- |
| `project` | name, summary, user roles, language of tickets and specs |
| `repo` | code host, default branch, integration mode, branch, commit, and PR naming |
| `tracker` | tracker type, ticket key, stages, and the tracker's own settings |
| `layers` | the parts of the codebase, in delivery order (used for subtasks and plan order) |
| `commands` | format, lint, typecheck, and test commands (the verification gate) |
| `rules` | machine-checked rules: invariants, files that must change together, commit groups |
| `ui`, `i18n` | screens, breakpoints, theme and components, style rules, translation files |
| `review` | extra static checks and critical areas |
| `manual_test` | local services, health URLs, seed data, test users |
| `release` | tag format and release mode |
| `autonomy` | auto mode default, gates that always ask, critical decisions |
| `communication` | extra output rules, banned and allowed words |

The full schema with defaults and comments is in
[`sdlc.template.yaml`](skills/sdlc-config/references/sdlc.template.yaml). Two filled examples are in
[`examples/`](skills/sdlc-config/examples/): GitHub with direct integration, and YouTrack with pull
requests.

**`AGENTS.md` stays the source of your project rules.** Files such as `CLAUDE.md` or
`.github/copilot-instructions.md` should only point to it. `sdlc.yaml` keeps the part of the rules
that scripts can check.

## Auto mode and critical decisions

By default, the skills stop at every approval point: approve a plan, land a branch, create a ticket.
With auto mode on, they take the recommended option, say what they chose and why, and list every
automatic choice in the final report.

Critical decisions always stop, even in auto mode: a change of scope, security or permissions, a
project invariant, data loss, a breaking change, closing a ticket without the work, a release, or
anything that touches work this session did not create. You can add your own.

Set the default in `sdlc.yaml` (`autonomy.auto_mode`) and override it for one task in the chat:
"do PROJ-12 in auto mode", or "ask me before each step". Details:
[`autonomy.md`](skills/sdlc-config/references/autonomy.md).

## Output standard

Every report has the same shape: a title, a one-line summary with a fixed status (`DONE`,
`NEEDS YOUR DECISION`, `BLOCKED`, `FAILED`, `IN PROGRESS`) and the one action you need to take, the
facts in a table, fixed sections, and a next step or a recommendation at the end. Review findings
always say what was found, why it matters, and how to fix it.

[`output_lint.py`](skills/sdlc-config/scripts/output_lint.py) checks reports, tickets, PR bodies,
and commit messages for filler words, unverified claims, missing sections, and leftover
placeholders. The rules: [`output-standard.md`](skills/sdlc-config/references/output-standard.md).

## Repository layout

```text
skills/
  sdlc-config/              settings skill + everything the other skills share
    references/             Step 0, schema, tracker adapters, code host, landing steps,
                            autonomy, Decision Brief, output standard, OpenSpec guide
    scripts/                sdlc_config.py (read the config), doctor.py, output_lint.py
    examples/               filled sdlc.yaml files
  sdlc-manual-test/scripts/ env_ready.py, stack_stop.py (local stack)
  sdlc-pr-review/scripts/   pr_review_checks.py, i18n_audit.py
  sdlc-*/SKILL.md           one folder per skill
```

## Contributing

Improvements found while using the skills in a real project are welcome.

1. Open an issue that describes the problem and the project situation where it showed up.
2. Keep skills project-agnostic: a project value belongs in `sdlc.yaml`, not in a skill.
3. A new tracker or code host goes in a new adapter file that implements every operation of
   [`tracker-contract.md`](skills/sdlc-config/references/tracker-contract.md) or
   [`code-host.md`](skills/sdlc-config/references/code-host.md).
4. Lint what you write: `python3 -I skills/sdlc-config/scripts/output_lint.py --kind artifact --template <file>`.

## Origin

These skills started in a private game project, where they grew through daily use, and were then
made project-agnostic. [`github-direct-game.yaml`](skills/sdlc-config/examples/github-direct-game.yaml)
shows a configuration of the same shape for a fictional game.

## License

[MIT](LICENSE)
