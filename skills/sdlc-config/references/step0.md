# Step 0 — Load the project (every sdlc skill runs this first, starting with the configuration gate)

Run these steps in order before any phase of an `sdlc-*` skill. Keep the output to one short
"Project" line unless something is missing.

In this file and in every skill, `<config>` means the folder of the `sdlc-config` skill. It sits next
to the other sdlc skills, so from any skill it is `../sdlc-config/`.

## 0.1 Configuration gate (always first)

No sdlc skill runs on a missing or incomplete configuration. Before any other step — before reading a
ticket, creating a branch, or asking a question — run the readiness check for **this** skill:

```bash
python3 -I <config>/scripts/sdlc_config.py ready --skill <this skill's name>
```

It looks for `.agents/sdlc.yaml` (then `.sdlc.yaml`, `.claude/sdlc.yaml`) from the repository root and
checks that the file parses, the schema version is supported, the base keys are present and valid
(`project.name`, `tracker.type` and its settings, `repo.slug`, known values for `repo.host`,
`repo.integration`, `release.mode`, …), and that the sections this skill needs exist (for example
`manual_test` for `sdlc-manual-test`, `ui` for `wild-frontend-designer`, a verification command for
kickoff and review).

- **`RESULT READY`:** write one line `Config: ready (.agents/sdlc.yaml)` and continue with 0.2. Refer
  to values as `{{path.to.key}}`; missing optional keys use the defaults in
  `<config>/references/sdlc.template.yaml`.
- **`RESULT NOT_READY`:** stop this skill. Run no phase of it. Send this report, then start
  `sdlc-config` at once:

  ```markdown
  # Config Needed: <skill name>

  > **TL;DR** — BLOCKED: `<skill name>` needs a complete `.agents/sdlc.yaml`. **You need to:** answer the `sdlc-config` questions that follow.

  | Missing or invalid | Problem |
  | :--- | :--- |
  | `<key>` | <problem from the check> |

  **Next step:** `sdlc-config` <sets up the project | completes these keys>; then I continue with your request: "<the user's request>".
  ```

  - No file → `sdlc-config` **setup** workflow.
  - File exists → `sdlc-config` **update** workflow, for the listed keys only.
  - When `sdlc-config` has written the file and `ready` passes, **resume the original skill** with the
    user's original request. Do not ask the user to repeat it.
  - The user declines the setup → stop and say in one line that this skill cannot run without it.
    Never guess the configuration.

`sdlc-config` itself does not run this gate.

Scripts read the same file with `python3 -I <config>/scripts/sdlc_config.py get <key>` (prints JSON).

## 0.2 Output standard

Load `<config>/references/principles.md` (who owns Define, Execute, and Evaluate, and the
rules that follow) and `<config>/references/output-standard.md`. The output standard is mandatory for **every** output: reports, step
messages, tickets, specs, commit messages, PR bodies, comments, and report files. Also load
`{{communication.standard}}` when set: it adds project rules and never removes standard ones.

Before an artifact, report file, or commit message is written or sent, lint it and fix every ERROR:
`python3 -I <config>/scripts/output_lint.py --kind report|artifact|commit <file>`. Write the final
chat report of a skill run to `$SCRATCH/<skill>-report.md`, lint it, then send it.

When a command fails because a tool is missing, too old, or not logged in (`command not found`,
`authentication required`, an MCP server that is not loaded), stop that step and run the doctor of
`sdlc-config` (`python3 -I <config>/scripts/doctor.py`). Report what it found and the fix; do not
install anything without the user's yes.

## 0.3 Tracker adapter

Load `<config>/references/tracker-contract.md` (the operations every tracker provides), then the
adapter for `{{tracker.type}}` that it names: `github`, `gitlab`, `jira`, `linear`, `youtrack`, or
`custom`. With `none` there is no tracker: tickets are free text from the user; skip tracker writes
and say so in reports.

The skills name tracker **operations** (`read`, `comments`, `children`, `parent`, `search`,
`list-epics`, `create`, `edit`, `comment`, `set-stage`, `close-done`, `close-not-planned`,
`link-child`, `unassign`, `read-adr`). The adapter says how to run each one.

## 0.3b Code host

Load `<config>/references/code-host.md`. The skills name code-host **operations** (`pr-create`,
`pr-checks`, `pr-merge`, `release-create`, …); that file maps them to `gh` (GitHub) or `glab`
(GitLab). The tracker and the code host are independent.

Ticket ids match `{{tracker.key_prefix}}-<number>` (case-insensitive). In the skills:

| Placeholder | Meaning | Example |
| :--- | :--- | :--- |
| `<ID>` | ticket id as written | `CD-12`, `PROJ-7`, `ENG-42` |
| `<id>` | ticket id, lowercase | `cd-12` |
| `<n>` | the number only | `12` |
| `<ID-URL>` | `{{tracker.issue_url}}` with the id filled in | `https://github.com/acme/app/issues/12` |

## 0.4 Integration mode

`{{repo.integration}}` says how finished work reaches `{{repo.default_branch}}`:

| Value | Meaning |
| :--- | :--- |
| `pr` | Push the ticket branch, open a pull request, merge it after review |
| `direct` | Never push the ticket branch, never open a pull request. Squash-commit the branch onto an up-to-date default branch locally and push the default branch |

The steps for both modes are in `<config>/references/integration.md`. Every skill that ends work
follows that file; never improvise a push.

## 0.5 OpenSpec

If `{{openspec.enabled}}` is true, load `<config>/references/openspec.md`.
If `openspec context --json` reports no root, treat OpenSpec as disabled for this run, say so in the
report, and never run `openspec init` on your own.

## 0.6 Project rules

**`AGENTS.md` is the single source of agent rules.** Read, when present:

1. The root `AGENTS.md`, and every nested `AGENTS.md` in a folder the work touches (for example
   `client/AGENTS.md`). A nested file adds to the root one for its folder; when they disagree, the
   file closest to the changed code wins.
2. `openspec/config.yaml` (`context` and `rules`) and `{{rules.*}}` in `sdlc.yaml` (the
   machine-checked copy of rules that `sdlc-config` took from `AGENTS.md`).

They are constraints for every phase. Do not copy them into the chat.

**Provider files only point to `AGENTS.md`.** `CLAUDE.md`, `GEMINI.md`,
`.github/copilot-instructions.md`, `.cursor/rules/*`, `.windsurfrules`, `.clinerules` and similar exist
so each agent tool finds `AGENTS.md` (an `@AGENTS.md` import, a symlink, or one line "Follow
AGENTS.md"). Do not read them as a rules source. If one holds rules that `AGENTS.md` does not have,
follow them for this run, and add one line to the report: `Rule drift: <file> has rules missing from
AGENTS.md (<short list>). Recommendation: move them to AGENTS.md.`

When `AGENTS.md` and `sdlc.yaml` disagree, `AGENTS.md` wins; say so and recommend updating
`sdlc.yaml` with `sdlc-config`.

**New standing rules go to `AGENTS.md`** (prose), plus `sdlc.yaml` when a skill must check them
(`rules.*`, `review.static_checks`). Never write a rule into a provider file. Changing `AGENTS.md`
needs the user's yes.

Some rules are checked by the skills in a fixed way:

| Key | Used for |
| :--- | :--- |
| `rules.invariants` | One testable sentence each. Grill asks about them, kickoff reports them, review treats a violation as a BLOCKER |
| `rules.paired_files` | Groups of files that must change together (for example a protocol and its mirror). A side is a path, or `{ path, section }` to count only changes inside one Markdown section. One side changed alone = BLOCKER |
| `rules.commit_groups` | Path groups that must not share one commit (for example backend and frontend). Make one commit per group |
| `rules.related_skills` | Project skills to load before editing an area |

## 0.7 Verification gate

"Run the verification gate" means: run, in this order, every command in `{{commands.format_check}}`,
`{{commands.lint}}`, `{{commands.typecheck}}`, and `{{commands.test}}` (skip empty ones). Any failure
stops the gate. Report each command with PASS / FAIL.

**Skip a tree that already passed.** The gate checks files, so the same files need no second run:

1. After every command passes, and `git status --porcelain` prints nothing, append
   `<tree-sha> <YYYY-MM-DD HH:MM>` to `$SCRATCH/gate-passed.txt`, where `<tree-sha>` is
   `git rev-parse HEAD^{tree}` (it names the file contents, not the commit).
2. Before you run the gate, skip it only when `git status --porcelain` prints nothing **and** the
   tree SHA is in that file. Write one line: `Gate: skipped — tree <short-sha> passed at <HH:MM>`.
3. Any other case runs the gate: a new tree (a rebase, a merge, or an archive commit changes it),
   uncommitted changes, or no file.

## 0.8 Autonomy

Load `<config>/references/autonomy.md`. Decide whether auto mode is on (the user's words in this
current task win over `{{autonomy.auto_mode}}` until that task ends; default off) and say it once in the first report line.
Every approval point in the skills names its **gate id** (for example "gate `plan.approve`"):

- **Auto mode off:** stop at the gate, as the skill describes.
- **Auto mode on:** pass the gate with the recommended option, unless the gate is set to `ask` in
  `{{autonomy.gates}}` or the decision is **critical** (`{{autonomy.critical}}`,
  `{{autonomy.critical_extra}}`). Write `Auto: <gate> → <choice> — <reason>` and list it in the final
  report.
