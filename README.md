<div align="center">

<a href="#quick-start">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset=".github/assets/banner-dark.svg">
    <img alt="sdlc-skills: AI executes. You define and you evaluate. Define: Idea, Ticket, Plan. Execute: Code. Evaluate: Test, Review, Release. Gates between the parts." src=".github/assets/banner-light.svg" width="100%">
  </picture>
</a>

**AI executes. You define and you evaluate.**

[![Release workflow](https://github.com/danipl/sdlc-skills/actions/workflows/release-please.yml/badge.svg)](https://github.com/danipl/sdlc-skills/actions/workflows/release-please.yml)
[![Release](https://img.shields.io/github/v/release/danipl/sdlc-skills?sort=semver)](https://github.com/danipl/sdlc-skills/releases)
[![npm](https://img.shields.io/npm/v/sdlc-skills?logo=npm)](https://www.npmjs.com/package/sdlc-skills)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Skills](https://img.shields.io/badge/skills-13-8250df.svg)](#skills)
[![GitHub stars](https://img.shields.io/github/stars/danipl/sdlc-skills?style=flat&logo=github)](https://github.com/danipl/sdlc-skills/stargazers)
<br>
[![Claude Code](https://img.shields.io/badge/Claude_Code-ready-d97757?logo=claude&logoColor=white)](#supported-tools)
[![Codex](https://img.shields.io/badge/Codex-ready-000000?logo=openai&logoColor=white)](#supported-tools)
[![OpenCode](https://img.shields.io/badge/OpenCode-ready-2f81f7)](#supported-tools)
[![OpenSpec](https://img.shields.io/badge/plans-OpenSpec-3fb950)](https://github.com/Fission-AI/OpenSpec)

[Quick start](#quick-start) ·
[Install](#install) ·
[Skills](#skills) ·
[Configuration](#configuration) ·
[Auto mode](#auto-mode-and-critical-decisions) ·
[PR triage](#pr-triage-and-auto-merge) ·
[Contributing](#contributing)

</div>

---

Agent skills that run the software development lifecycle for AI coding agents. The work has three
parts: you **define** the question (idea, ticket, plan), the AI **executes** it (code, tests,
reports), and you **evaluate** the result (manual test, review, release). Gates are the points
where a skill stops and asks you, so the decisions that matter stay yours.

The skills work with Claude Code, Codex, OpenCode, and other agents that load skills from a
`SKILL.md` folder. They know nothing about your project until you describe it once in
`.agents/sdlc.yaml`.

```mermaid
flowchart LR
    subgraph DEFINE["Define (you)"]
        direction TB
        A["Idea: sdlc-grill"] --> B["Ticket: sdlc-ticket-create, sdlc-ticket-research, sdlc-ticket-audit"]
        B --> C["Plan: sdlc-ticket-kickoff, sdlc-epic-delivery"]
    end
    subgraph EXECUTE["Execute (AI)"]
        direction TB
        D["Code and tests: sdlc-ticket-kickoff, sdlc-epic-delivery, wild-frontend-designer"]
    end
    subgraph EVALUATE["Evaluate (you)"]
        direction TB
        E["Test: sdlc-manual-test"] --> F["Review: sdlc-pr-review, sdlc-pr-feedback, sdlc-pr-triage"]
        F --> G["Release: sdlc-release"]
    end
    CFG["Project setup: sdlc-config"] -.-> DEFINE
    DEFINE -->|"gate: you approve the plan"| EXECUTE
    EXECUTE -->|"gate: you accept the result"| EVALUATE
```

## Why

AI agents write code fast, but each session invents its own process: it skips the plan, forgets a
project rule, or reports success without running anything. These skills split the work by owner:

- **Define (you).** Each ticket gets an [OpenSpec](https://github.com/Fission-AI/OpenSpec) plan that you approve before any code is written.
- **Execute (AI).** The agent builds the plan, runs the checks, and records every choice it made.
- **Evaluate (you).** A hands-on test, a review against your rules, and triage that tells you what needs a person.
- **Gates and critical decisions** stop and ask you; auto mode skips only the routine ones.

The full reasoning: [`docs/VISION.md`](docs/VISION.md).

## Skills

| Skill | Use it to | Say for example |
| :--- | :--- | :--- |
| `sdlc-config` | Describe your project once in `.agents/sdlc.yaml` | "set up sdlc for this project" |
| `sdlc-grill` | Stress-test an idea, one question at a time, until every decision is made | "grill this idea" |
| `sdlc-ticket-create` | Create a ticket, or an epic with subtasks, in a standard structure | "create a ticket for …" |
| `sdlc-ticket-research` | Understand a ticket you did not write: history, current code, functional and non-functional impact, open questions | "research PROJ-12" |
| `sdlc-ticket-audit` | Check an existing ticket before work: keep, update, or close; one ticket or an epic | "audit PROJ-12" |
| `sdlc-ticket-kickoff` | Branch, plan, approval, implementation, and landing of one ticket | "let's do PROJ-12" |
| `sdlc-epic-delivery` | Deliver a whole epic as an orchestrator: delegate investigation and implementation to fresh child sessions, publish once | "deliver epic PROJ-10" |
| `sdlc-manual-test` | Walk through a hands-on test of a branch, one check at a time | "manual test PROJ-12" |
| `sdlc-pr-review` | Review a branch or pull request against the plan and the rules, then land it | "review the PR for PROJ-12" |
| `sdlc-pr-triage` | After review and CI, decide if a PR can merge without a human, or list what a human must check; locally or in CI | "triage the PR for PROJ-12" |
| `sdlc-pr-feedback` | Judge each review comment (accept, reject, partial, defer), then fix | "address the review" |
| `sdlc-release` | Bump the version, write the changelog, tag, and publish | "cut a release" |
| `wild-frontend-designer` | Polish the UI live, screen by screen, ending in one ticket | "visual review" |

## Quick start

**1. Install the skills.** Run the installer with Node.js 18 or later, in the root folder of your
project. It copies every skill into the folder your agent reads, for this project only:

```bash
npx sdlc-skills install
```

To install for all your projects, in your home folder, add `--global`:

```bash
npx sdlc-skills install --global
```

With no `--agent`, it installs for every supported agent it finds on this machine. See
[Install](#install) for one agent, updates, and other ways to install.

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

## Install

### npm installer (recommended)

`npx sdlc-skills` copies the skills into the skills folder of each agent. Keep all skills in one
folder: they share files through `sdlc-config`, and the installer always installs them together.

| Agent | `--agent` | Project folder (default) | Global folder (`--global`) |
| :--- | :--- | :--- | :--- |
| Claude Code | `claude` | `.claude/skills` | `~/.claude/skills` |
| Antigravity | `antigravity` | `.agents/skills` | `~/.gemini/config/skills` |
| Codex | `codex` | `.agents/skills` | `~/.agents/skills` |
| OpenCode | `opencode` | `.agents/skills` | `~/.agents/skills` |
| Pi | `pi` | `.agents/skills` | `~/.agents/skills` |
| Qwen Code | `qwen` | `.agents/skills` | `~/.agents/skills` |
| Kilo Code | `kilocode` | `.agents/skills` | `~/.agents/skills` |

Agents that share a folder get one copy of the skills. The project folder is relative to the folder
you run the command in. When you do not pass `--project` or `--global`, `install` prints a note that
it installs into the current project only.

Install for chosen agents, into the current project:

```bash
npx sdlc-skills install --agent claude,codex,antigravity
```

Install for every supported agent:

```bash
npx sdlc-skills install --agent all
```

Install for every project, in your home folder:

```bash
npx sdlc-skills install --agent claude --global
```

Install into any other agent's skills folder:

```bash
npx sdlc-skills install --dir ~/.my-agent/skills
```

Update the copies in the current project to the latest version. A copy installed with `--global`
or `--dir` is updated only when you pass the same option again:

```bash
npx sdlc-skills@latest update
```

Show each agent, its folder in the current project, and the installed version (add `--global`
for the home folders):

```bash
npx sdlc-skills list
```

Remove the skills from the current project (add `--global` for the home folders):

```bash
npx sdlc-skills uninstall
```

The installer writes a `.sdlc-skills.json` file in each folder it installs into. It lists the skills
it owns, so `update` and `uninstall` touch only those folders and never your own skills. It does
not replace a skill folder it did not install, such as a symlink from an older manual install: add
`--force` to replace it. Add `--dry-run` to any command to see the changes without making them.

### Homebrew

On macOS or Linux with [Homebrew](https://brew.sh), install the same installer as a command. It
brings Node.js with it:

```bash
brew install danipl/tap/sdlc-skills
```

Then run it without `npx`, with the same commands and options as above:

```bash
sdlc-skills install
```

To update, upgrade the command first, then update the copies in each project:

```bash
brew upgrade sdlc-skills
```

```bash
sdlc-skills update
```

### Other ways to install

**[`skills` CLI](https://github.com/vercel-labs/skills)**, a generic installer for many agents.
Select all skills when it asks:

```bash
npx skills add danipl/sdlc-skills
```

**Claude Code plugin.** In Claude Code, add the marketplace and then install the plugin. Plugin
skills get the plugin name as a prefix, for example `sdlc-skills:sdlc-config`.

```text
/plugin marketplace add danipl/sdlc-skills
```

```text
/plugin install sdlc-skills@sdlc-skills
```

**From a git clone**, to work on the skills themselves. Symlinks keep the installed skills in step
with the clone:

```bash
git clone https://github.com/danipl/sdlc-skills.git ~/sdlc-skills
```

```bash
mkdir -p ~/.claude/skills && for s in ~/sdlc-skills/skills/*/; do ln -sfn "$s" ~/.claude/skills/"$(basename "$s")"; done
```

## Requirements

| Tool | Needed for |
| :--- | :--- |
| Node.js 18 or later | the `npx sdlc-skills` installer only |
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
| **Code hosts** | GitHub (`gh`), GitLab (`glab`). Other hosts work with direct integration; PR triage works on any host in CI, through a PR context file and a host-neutral action list |
| **CI systems** | PR triage: any CI system, with the generic two-stage pattern in the [triage CI guide](skills/sdlc-pr-triage/references/triage-ci.md) (GitHub Actions, GitLab CI, Bitbucket Pipelines, Azure Pipelines, Jenkins, …) |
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
| `research` | when kickoff, audit, and epic delivery run ticket research first (`ask`, `always`, `never`), where Context Briefs live |
| `triage` | PR triage: on or off, shadow mode or auto merge, risky paths per category, business rules, size limits, trusted accounts, project signal commands |
| `autonomy` | auto mode default, gates that always ask, critical decisions |
| `communication` | extra output rules, banned and allowed words, how diagrams show in the chat (`diagram`: `auto`, `visual`, `mermaid`, `ascii`) |

The full schema with defaults and comments is in
[`sdlc.template.yaml`](skills/sdlc-config/references/sdlc.template.yaml). Two filled examples are in
[`examples/`](skills/sdlc-config/examples/): GitHub with direct integration, and YouTrack with pull
requests.

**`AGENTS.md` stays the source of your project rules.** Files such as `CLAUDE.md` or
`.github/copilot-instructions.md` should only point to it. `sdlc.yaml` keeps the part of the rules
that scripts can check.

## Auto mode and critical decisions

Say "auto mode" or "auto mode off" in your prompt, and the skills use it for the whole session. If you
say nothing, the first skill that needs your approval asks one question: activate auto mode, Yes or No.

With auto mode off, the skills stop at every approval point: approve a plan, land a branch, create a ticket.
With auto mode on, they take the recommended option (including PR ready/draft and the final
manual-test ticket-comment and local-stack yes/no questions), say what they chose and why, and list
every automatic choice in the final report. Per-check manual-test answers and explicit
`autonomy.gates` `ask` overrides still stop.

Critical decisions always stop, even in auto mode: a change of scope, security or permissions, a
project invariant, data loss, a breaking change, closing a ticket without the work, a release, or
anything that touches work this session did not create. You can add your own.

Set `autonomy.auto_mode: true` in `sdlc.yaml` to start in auto mode with no question. Your words in the
chat always win: "do PROJ-12 in auto mode", or "ask me before each step". CI runs never ask. Details:
[`autonomy.md`](skills/sdlc-config/references/autonomy.md).

## PR triage and auto merge

`sdlc-pr-triage` runs at the end of the PR workflow, after CI and `sdlc-pr-review`. It answers one
question: even when the code is correct, does a human need to see this PR? It gives one of three
verdicts for the PR's head commit:

| Verdict | Meaning | What happens |
| :--- | :--- | :--- |
| `AUTO_MERGE` | No point needs a human, and CI and the review passed | the PR merges without a human review, pinned to the triaged commit |
| `HUMAN_REVIEW` | Something needs a human: security, a breaking change, data loss, business-critical logic, a new design or dependency, a rules change, a large diff | the report lists exactly what to check, with `file:line`, and requests the right reviewers |
| `BLOCKED` | Not ready to judge: CI is red, the review is not approved, the PR is a draft or has conflicts | the author fixes first; nobody is asked to review yet |

How it decides, in four layers:

1. **Prerequisites** (a script): CI passed on the head commit, a review approved that same commit,
   no open threads, the PR is mergeable.
2. **Hard signals** (a script, no model): risky paths, CI files, `feat!:` commits, removed OpenSpec
   requirements, migrations, destructive SQL, new dependencies, rules files, size, forks, and your
   own signal commands.
3. **Judgment** (the model): one YES / NO / UNSURE answer per category, with evidence. The model can
   only add reasons to stop, never remove one.
4. **Consistency check** (a script): checks the result again before anything merges.

It fails closed: an error or a fact it cannot check sends the PR to a human, never to a merge. The
config is read from the PR's base commit, so a PR cannot loosen the rules that judge it. Text in the
PR or the ticket never changes the rules; you can tighten them for one run in your prompt ("max 200
lines"), and loosen them only locally.

The same structure works in both places. Every run writes `triage.json` (for machines) and a
`triage.md` report generated from it (for people), in a folder outside the repository:

- **Locally**, the skill shows the report. It posts it on the PR and requests reviewers, or merges an
  `AUTO_MERGE` PR (in auto mode, or after one question).
- **In CI**, a first stage runs the agent with read-only rights and writes the files. A second stage
  runs no model: it checks the result again and comments, labels, sets the `sdlc/triage` status, or
  merges. Later steps read the verdict from `triage_gate.py outputs`.

**What `sdlc-config` does for triage.** Say "set up PR triage". It detects your risky paths (auth
code, migrations, API contracts, infrastructure), asks for your business rules, and writes the
`triage` section of `.agents/sdlc.yaml`, the one configuration for local and CI runs. It starts in
**shadow mode**: triage comments "would merge" but merges nothing until you trust it. It does not
write CI pipeline files and never changes host settings or secrets: it prints a checklist (create a
triage identity, store its token, require the `sdlc/triage` status) and the doctor checks what it can
read. To connect your CI system, follow the
[triage CI guide](skills/sdlc-pr-triage/references/triage-ci.md). When the shadow results are good,
say "turn on triage auto merge": that change goes through its own PR, which always needs a human.

The design and its reasons: [`docs/design/sdlc-pr-triage.md`](docs/design/sdlc-pr-triage.md).

## Output standard

Every chat report has a title, a one-line summary with a fixed status (`DONE`,
`NEEDS YOUR DECISION`, `BLOCKED`, `FAILED`, `IN PROGRESS`) and the one action you need to take, required
facts in a table, only applicable analysis sections, `## Decisions`, and a next step or recommendation at
the end. Omit unused optional analysis sections instead of printing `N/A`; ticket and PR body formats stay
unchanged. Review findings always say what was found, why it matters, and how to fix it.

[`output_lint.py`](skills/sdlc-config/scripts/output_lint.py) checks reports, tickets, PR bodies,
and commit messages for filler words, unverified claims, missing required sections, and leftover
placeholders. The rules: [`output-standard.md`](skills/sdlc-config/references/output-standard.md).
Every chat report ends with a `## Decisions` section before its final line: what you decided, what the
agent decided, and what is still open. The agent's rules for the three parts are in
[`principles.md`](skills/sdlc-config/references/principles.md).

Before you approve a plan, `design.md` has a Design Review when required: a diagram of the code paths,
the state machines and interfaces the change adds or changes (with a code preview of each interface), a
SOLID check, and what existing code it reuses. Chat reports may omit the optional Design Review summary
when it does not apply. You can give feedback on any part, or ask for a blast radius analysis (what else
the change can break). [`design_check.py`](skills/sdlc-config/scripts/design_check.py) checks its format,
and `sdlc-pr-review` checks the code against it. The rules:
[`design-review.md`](skills/sdlc-config/references/design-review.md).

## Repository layout

```text
cli/sdlc-skills.js          npm installer (npx sdlc-skills)
docs/design/                design notes for larger features
test/                       installer tests (npm test)
  check_skills.py           skill structure gate: frontmatter, sizes, triggers, links, paths
  python/                   unit tests for the skill scripts (python3 -m unittest)
.claude-plugin/             Claude Code plugin and marketplace manifests
skills/
  sdlc-config/              settings skill + everything the other skills share
    references/             Step 0, schema, tracker adapters, code host, landing steps,
                            autonomy, research gate, Decision Brief, design review, output standard,
                            OpenSpec guide
    scripts/                sdlc_config.py (read the config), doctor.py, output_lint.py, design_check.py
    examples/               filled sdlc.yaml files
  sdlc-manual-test/scripts/ env_ready.py, stack_stop.py (local stack)
  sdlc-pr-review/scripts/   pr_review_checks.py, i18n_audit.py
  sdlc-pr-triage/
    scripts/                triage_gate.py (prerequisites, verdict, verify, plan, act), triage_signals.py,
                            triage_hosts.py (GitHub and GitLab adapters)
    references/             CI guide, JSON schemas for triage.json, pr-context.json, actions.json
  sdlc-*/SKILL.md           one folder per skill
```

## Contributing

Improvements found while using the skills in a real project are welcome. The rules for
contributors, people and AI agents alike, are in [`AGENTS.md`](AGENTS.md).

## Releases

Releases are automatic. [Release Please](https://github.com/googleapis/release-please) keeps a
release pull request open on `main`, built from the Conventional Commit messages. Merging that pull
request does three things:

1. It sets the new version in `package.json`, `.claude-plugin/plugin.json`, and `CHANGELOG.md`.
2. It creates the git tag and the GitHub Release.
3. The `publish-npm` job in [`release-please.yml`](.github/workflows/release-please.yml) runs the
   installer tests and publishes the package to npm.

The job uses npm trusted publishing: npm checks the GitHub Actions identity, so the repository stores
no npm token. One-time setup on [npmjs.com](https://www.npmjs.com), in the `sdlc-skills` package
settings, under **Trusted Publisher**: GitHub Actions, repository `danipl/sdlc-skills`, workflow
`release-please.yml`, environment `npm`. If npm does not offer this setting before the package
exists, publish the first version once from your machine with `npm publish`; the job skips a version
that is already on npm.

## Origin

These skills started in a private game project, where they grew through daily use, and were then
made project-agnostic. [`github-direct-game.yaml`](skills/sdlc-config/examples/github-direct-game.yaml)
shows a configuration of the same shape for a fictional game.

## License

[MIT](LICENSE)
