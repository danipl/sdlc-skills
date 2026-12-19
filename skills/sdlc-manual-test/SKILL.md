---
name: "sdlc-manual-test"
description: "Use this skill when the implementation of a branch is done and the developer wants to test it by hand before it lands — e.g. 'walk me through testing this', 'guide me through the checks', 'manual test <ID>', 'smoke test my branch', 'let me check it works', 'guíame para probar esto', 'prueba manual de <ID>', '/sdlc-manual-test'. Input is a ticket, subtask, or epic id, an OpenSpec change, and/or a free-text description of what to test. Tests only the scope the request names: a ticket or epic → only what those tickets changed; a named screen or feature → only that feature; nothing named → only the changes made in this session. Proposes one check per behavior the scope changed, each as short as possible, makes the local stack ready with env_ready.py in the background (from manual_test in .agents/sdlc.yaml), guides the developer one check and one step at a time with pre-checked expected results, shows a results table after each check and asks pass: / bug: / improvement: / help:, runs browser developer-tool checks itself, files out-of-scope follow-up tickets automatically, fixes in-scope bugs and re-runs affected checks, and ends with a summary. Optional step of sdlc-ticket-kickoff Phase 6. Not for reviewing code (sdlc-pr-review) and not for writing automated tests."
user-invocable: true
triggers:
  - "walk me through testing"
  - "guide me through the checks"
  - "manual test"
  - "manual verification"
  - "smoke test my branch"
  - "let me check it works"
  - "guíame para probar"
  - "prueba manual"
  - "/sdlc-manual-test"
argument-hint: "[ticket / subtask / epic id] [openspec/changes/<name>/] [<base branch or commit>] [fresh] [free-text scope]"
metadata:
  stage: "After implementation, before landing (optional step of sdlc-ticket-kickoff Phase 6)"
  language_policy: "Converse in the user's language; report file and tickets in project.artifact_language"
---

# SDLC Manual Test

Part: Evaluate · Guards: `manual_test`, `ticket.create`, `ticket.update` · [Principles](../sdlc-config/references/principles.md)

> **Step 0 (mandatory, before anything else):** follow
> [`../sdlc-config/references/step0.md`](../sdlc-config/references/step0.md). It starts with the
> configuration gate: `sdlc_config.py ready --skill sdlc-manual-test`. When the result is `NOT_READY`, stop,
> hand off to `sdlc-config`, and resume this request when the config is ready.
>
> **Output standard (mandatory):** every output follows
> [`../sdlc-config/references/output-standard.md`](../sdlc-config/references/output-standard.md):
> the fixed report skeleton (title, TL;DR with a status, facts table, fixed sections, `Next step` or
> `Recommendation` last), plain English, no AI slop, and findings as What / Why it matters / Fix.
> Lint artifacts, report files, and commit messages with `output_lint.py` before writing or sending them.
>
> **Exception for this skill:** check-loop messages (Phase 3) are short step messages, not reports.
> They do not start with a TL;DR line. The Phase 7 final summary does.

The developer, not the agent, decides whether each change works. The agent makes the local
environment ready by itself, prepares each check, gives the exact steps and expected result, asks for
the result after every check, helps when the developer is blocked, and records the answer. The agent
is **proactive**: it decides the checks from the scope, does not ask the developer to validate them,
and does not ask permission for the next obvious step. When the checks end, it creates the follow-up
tickets that are clearly needed, fixes the bugs that belong to this session, re-runs the affected
checks, and ends with a summary.

```mermaid
graph TD
    A["Trigger: ticket/epic, feature in words, or nothing (= this session)"] --> B["Phase 0: Preflight + start env_ready.py in the background"]
    B --> C["Phase 1: Pick the scope, then one check per changed behavior (no confirmation asked)"]
    C --> D["Phase 2: Environment card"]
    D --> E["Phase 3: Check loop - one step per message"]
    E -->|help| E
    E --> F{"Phase 4: Gate + sort every item"}
    F -->|All passed, no notes| K["Phase 7: Final summary"]
    F -->|Bugs, fails, skips, improvements, or problems not caused by this branch| G["Phase 5: Follow-up tickets (out of scope + mid/big = automatic; off-topic quick win = ask)"]
    G --> H["Phase 6: Fix in-scope bugs now, no approval needed"]
    H -->|Re-run the checks a fix affects, automatic| E
    H --> K
```

---

## Core principles

1. **The developer decides.** Never mark a check as passed on the developer's behalf, even when logs
   or the page look correct. The agent compares; the developer decides.
2. **No code changes during the check loop.** Fixes happen only in Phase 6, after the gate has sorted
   every item.
3. **Be proactive; ask only when the choice is the developer's.**
   - **Do without asking:** pick the checks, start the local stack via `env_ready.py`, decide severity
     and outcome of bugs, create follow-up tickets that are out of scope and medium or big (Phase 5),
     fix in-scope bugs and commit each fix (Phase 6), and re-run affected checks.
   - **Ask first:** an off-topic quick win (Phase 5, gate `ticket.create`), a ticket comment
     (Phase 7, gate `ticket.update`), and stopping processes owned by another checkout (always: critical
     `foreign_work`). In auto mode the first two follow the recommendation; the check loop always
     needs the developer's answers.
   - **Never without a yes:** push, open a PR, or merge. Landing is a choice the user makes in
     `sdlc-ticket-kickoff` Phase 6.
4. **The agent runs the environment; the developer runs the checks.**
   - **Environment (Phases 0 and 2):** the agent runs `env_ready.py`, the seed command
     (`{{manual_test.seed}}`), and any fix. The developer runs no setup command.
   - **Browser developer tools are the agent's job.** The developer only clicks and types in the app.
     Every step that needs the browser console, JavaScript, network tab, storage, logins, or viewport
     resizing is run by the agent itself when browser tools are available, never handed to the
     developer as a console snippet.
   - **Checks (Phase 3):** the developer performs the actions under test. During a check the agent
     runs only read-only commands (logs, health URLs, reading page / console / network).
5. **Every command returns control.** Never follow logs (`tail -f`), run foreground servers, or open
   interactive shells. Never run anything in `{{manual_test.forbidden_commands}}`.
6. **One check per message, and an answer after every check.**
7. **Save progress after every answer.** The report file must survive an interrupted session.
8. **One message format, no dialogs.** Everything the developer needs arrives in the chat message,
   always in the same structure. Never use a popup / button question tool in this skill: answers are
   free text.
9. **Full, copy-ready URLs and commands.**
   - **URLs are absolute plain text** (never in a code block): protocol, host, port, and path.
   - **Commands run as pasted** in their own fenced `bash` block, starting with
     `cd <absolute path of this checkout> && ` when path-dependent.
   - **No blanks for the developer:** fill in every placeholder before sending.

---

## Toolkit

Scripts live in this skill's `scripts/` folder (below: `$S`). State, PIDs, and logs live in
`$(git rev-parse --absolute-git-dir)/manual-checks/` (below: `$M`), one set per checkout and never
committed. Both scripts read `manual_test` from `.agents/sdlc.yaml`.

| Script | What it does | Changes state? |
| :--- | :--- | :--- |
| `python3 -I $S/env_ready.py [--ticket <ID>] [--fresh]` | Installs, builds, and starts each service in `{{manual_test.services}}` only when needed (down, or its `restart_on` paths changed), waits for its health URL, and prints `CARD key=value` lines + `RESULT READY / NEEDS_DECISION / FAIL`. With the simple form it runs `{{manual_test.start}}` and waits for `{{manual_test.health}}`. | Yes |
| `python3 -I $S/env_ready.py --check` | Read-only diagnosis: prints `WOULD` lines, changes nothing. | No |
| `python3 -I $S/stack_stop.py` | Stops only the services this checkout started (or runs `{{manual_test.stop}}`). | Yes |

**Restart stamp (`$M/<service>.stamp`):** a hash of `HEAD` plus uncommitted changes under the
service's `restart_on` paths. A service restarts only when the stamp changed, it is down, or with
`--fresh`. Services with hot reload (for example a web dev server) need no `restart_on`.

---

## Input

- A ticket, subtask, or epic id (`<ID>`, or `#<n>` for GitHub / GitLab Issues): tracker `read`; for an epic also
  tracker `children`.
- A path under `openspec/changes/` — the **change directory**.
- A branch name or commit SHA — the **base** to compare against.
- `fresh` — rebuild and restart every service (`--fresh`).
- Any other text — **what to test**, for example "mobile draft screen" or "invite flow".

---

## Phase 0: Preflight

1. **Note the start time** (`date '+%H:%M:%S'`).
2. **Start the environment now, in the background:**
   ```bash
   python3 -I <S>/env_ready.py [--ticket <ID>] [--fresh] > "$(git rev-parse --absolute-git-dir)/manual-checks/env-ready.out" 2>&1
   ```
   Say in one line: "I am preparing the local stack in the background; you do not need to run
   anything." Do not wait for it: go on with the steps below and Phase 1.
3. **Base.** The base from the input, otherwise `{{repo.remote}}/{{repo.default_branch}}`
   (`git fetch` first).
4. **Uncommitted changes.** Run `git status --short`.
5. **Change directory.** The one from the input, otherwise the folder in `openspec/changes/` matching
   `<id>-*`.
6. **Report path.** `<key>` is `<id>` or the branch name with `/` replaced by `-`.
   - With a change directory: `openspec/changes/<change>/manual-checks-<key>.md` (committed with the change).
   - Without one: `$M/<key>.md`.
7. If the report already exists, show its progress and ask: resume from the first open check, or
   start again. **Recommendation:** resume — earlier answers are still valid unless the code changed since.

---

## Phase 1: Scope, then checks

Test exactly what the scope changed, and nothing around it.

### 1.1 Pick the scope (first matching row)

| The developer gave | The scope is | How to find it |
| :--- | :--- | :--- |
| A ticket or subtask, with or without text | Exactly what that ticket changed. Text narrows it. | Commits mentioning `<ID>`: `git log --oneline --grep='<ID>' <base>..HEAD` (fallback to the default branch if it already landed), plus the ticket's Definition of Done and OpenSpec change |
| An epic | What each of its subtasks changed. | Read the epic and its children, then do the row above for each subtask |
| A screen, feature, or flow in words, no ticket | Only that feature, as it works now. | Find its files and test its main path plus any cases named |
| Nothing | Only the changes made **in this session**. | Files edited and commits made in this conversation (fallback: branch diff vs base) |

Write the scope in one line, for example `Scope: what CD-4 changed (responsive layout of Home, Lobby, Game, GameOver).`

### 1.2 Turn the scope into checks

1. Read only the diff of the scope.
2. Make **one check per observable behavior** the scope changed: a screen layout (at the widths in
   `{{ui.breakpoints}}` the change affects), a flow, a permission (two different roles from
   `{{project.roles}}`), data that one user must not see (two users side by side), a reconnect, or an
   error state.
3. **Leave out:**
   - parts of the product the scope did not change;
   - changes with no observable effect (refactors, docs, test-only) — run the verification gate in the
     background and report the result in the summary.
4. Link each check to its source (DoD item, `#### Scenario:` in the delta specs, `tasks.md` task id,
   or "session change").
5. Show the list as plain short text (scope line + numbered checks). Do **not** ask the developer to
   confirm the list. Write it to the report and go to Phase 2.

---

## Phase 2: Environment card

### 2.1 Read the env-ready result

Read `$M/env-ready.out` and act on its last line:

| Last line | What the agent does |
| :--- | :--- |
| `RESULT READY` | Go to 2.2. The `CARD key=value` lines hold the card values |
| `RESULT NEEDS_DECISION` | Show the `DECISION` line with a recommendation. On yes, run `ON_YES`, then run `env_ready.py` again. On no, stop and report BLOCKED |
| `RESULT FAIL` (build or compile error of this branch) | Record a **Blocker** bug with the log lines, skip the check loop, and go to Phase 4 (usual decision: fix in this session) |
| `RESULT FAIL` (environment cause: port conflict, missing tool, missing `.env` value) | Explain the cause from the log lines, fix it if safe (for example copy a missing key from `{{manual_test.env_example}}`), retry at most twice, else report BLOCKED |

Then, when `{{manual_test.seed}}` is set and the checks need data, run it (it must return control)
and confirm the data exists with a read-only query or URL. Seed users are listed in
`{{manual_test.seed_users}}`.

### 2.2 Environment card

Show the card once, filled in:

````markdown
### Environment ready (<setup seconds> s: <actions, or "nothing to do">)

**App:** <main URL, from manual_test.urls or the first service health URL>

**Other URLs:** <one per line: name — URL>

**Logs (last 80 lines):**
```bash
tail -n 80 "<absolute path of the service log>"
```

<one line per tip in manual_test.tips, for example "Open a second tab to join as player 2">

Reply `help:` at any time: I can inspect the logs or the browser state for you.
````

Then show Check 1 **in the same message**.

---

## Phase 3: Check loop

Every check message has exactly these four parts:

````markdown
### Check 1 of <N> · <short title>

<What we are checking: one or two plain sentences.>

**Steps:**
1. Open <full URL>
2. <next exact action>

**Expected:**
- <what must happen>
- <what must NOT happen, only if it matters>

**Reply:** `done` when you finished the steps · `help:` <what is wrong>
````

Before you send a check, pre-check what you can read-only (the URL answers, the seed data exists, the
element is on the page), so the expected result is right.

When the developer replies `done`, collect read-only evidence (service logs, browser console /
network / page if browser tools are attached) and send the results table:

````markdown
### Check 1 of <N> · <short title> — results

| # | Step | Expected | What I saw | Result |
| :--- | :--- | :--- | :--- | :--- |
| 1 | <short step> | <expected> | <evidence or "visual check"> | ✅ as expected / ❌ different / ❓ your call |

**Did the check go well?** `pass:` · `bug:` <what is wrong> · `improvement:` <your idea> · `help:` <what you need>
````

After the developer's answer:
- Decide the outcome (`pass`, `fail`, `bug`, `skip`) and bug severity (**Blocker**, **Major**,
  **Minor**) yourself in one short line. Never ask "which severity?".
- Update the report file immediately after every answer.
- Record problems this branch did not cause under **"Observed, not caused by this change"** with
  evidence (for example: the same problem on the default branch).
- After the last check, state the verdict in one line: any open Blocker or Major → **not ready**; only
  Minor bugs or improvements → **ready with notes**; nothing open → **ready**.

---

## Phase 4: Gate

- **All checks passed, no improvements, nothing "Observed, not caused by this change":** go to Phase 7.
- **Otherwise:** sort every item (the agent decides, does not ask), then run **Phase 5 (follow-up
  tickets) first** and **Phase 6 (fixes in this session) second**:
  - **Fix in this session** — in scope and small or medium (always for an in-scope Blocker) → Phase 6.
  - **Follow-up task in this change** — in scope, too big or risky now → Phase 5 (`tasks.md` or a subtask).
  - **Separate ticket** — clearly out of scope and medium or big → Phase 5 (automatic, via `sdlc-ticket-create`).
  - **Off-topic quick win** — out of scope, a few lines → Phase 5 (ask).
  - **Not a bug / Note only / Not now** → report only.

---

## Phase 5: Follow-up tickets (first)

1. For each automatic out-of-scope medium or big item, create the ticket at once with
   `sdlc-ticket-create` (type bug or feature) with repro steps, expected vs observed, severity, and
   full URLs. Record each id in the report.
2. For follow-up tasks in the change, update `tasks.md` via `openspec-update-change` (or create a
   subtask if it is deferred past this change).
3. Report in one short message which tickets were created and what goes to Phase 6, and ask about any
   off-topic quick win without blocking Phase 6.

---

## Phase 6: Fixes in this session (second)

1. Confirm the branch is not `{{repo.default_branch}}`. Write a failing test first when possible, then
   the fix. Commit each fix on the branch (`{{repo.commit_pattern}}`, summary `Fix <short description>`;
   one commit per `{{rules.commit_groups}}` group). Run the verification gate. Never push.
2. Run `env_ready.py --ticket <ID>` again (it restarts only the services whose code changed), then
   **re-run automatically, with the Phase 3 loop, every check the fixes can affect**.
3. A new bug found in the re-run goes through Phase 4 again.

---

## Phase 7: Final summary

Print this in chat and save the full version in the report file:

```markdown
# Manual Test: [<ID>] <Title or scope>

> **TL;DR** — DONE: <READY TO LAND | READY WITH NOTES | NOT READY> — <P>/<M> checks passed · bugs: <b> Blocker, <j> Major, <n> Minor · <I> improvements. **You need to:** <one action>.

**Scorecard:** <P> passed · <F> failed · <B> bug · <S> skipped/blocked · setup <mm:ss> · total <mm:ss> · Base `<base>` @ `<sha>` → `<branch>` @ `<sha>` · Report `<absolute path>`

**Follow-up tickets created (Phase 5):** <ID title, or "none"> · **Fixed in this session (Phase 6):** <`<sha>` short description, or "none">

**App tested:** <URL>

| # | Check | Outcome | Decision / Link |
| :--- | :--- | :--- | :--- |

**Bugs:**
| Severity | Check | Expected | Observed | Decision / Link |
| :--- | :--- | :--- | :--- | :--- |

**Improvements:**
| Check | Idea | Raised by | Decision / Link |
| :--- | :--- | :--- | :--- |

**Scope:** <scope line from Phase 1.1>

**Automated tests (run by the agent):** <command → passed / failed, or "none">

**Coverage gaps:** <DoD items or scenarios no check tested, or "none">

**Observed, not caused by this change:**
| Check | Problem | Decision / Link |
| :--- | :--- | :--- |

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| <one line each; with none, write only `N/A — no decisions` under the heading> | <You / Agent / Agent (auto) / Deferred> | <file or section> |

**Next step:** <return to sdlc-ticket-kickoff Phase 6 | land it | what blocks it>.
```

**Then ask two short questions in order (plain text, `yes · no`):**
1. **Ticket comment** (only with a ticket): show a short draft (TL;DR, bugs table, improvements
   table, report path) and ask whether to post it (tracker `comment`).
   **Recommendation:** post it — the ticket then records what was tested and what is open.
2. **Local stack after the test:** keep it running or stop it? **Recommendation:** keep it running if
   a fix or follow-up check is next; stop it if landing is next. On "stop", run `stack_stop.py`.

When called from `sdlc-ticket-kickoff`, return to its Phase 6 choice with `<passed>/<total>`, the
verdict, and the report path.
