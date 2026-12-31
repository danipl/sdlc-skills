# Research gate — run ticket research first, only when it helps

`sdlc-ticket-research` writes a **Context Brief**: why the ticket exists, what the code does today,
and what the change will affect. `sdlc-ticket-kickoff`, `sdlc-ticket-audit`, and `sdlc-epic-delivery`
run this gate right after they read the ticket. The gate decides one of four things: **reuse** a
brief that already exists, **run** the research now, **ask** the user, or **skip** it.

The gate never asks when the answer is clear. A question on every run teaches people to say "no"
without reading it.

## 1. Find a brief

`<BASE>` = `{{repo.remote}}/{{repo.default_branch}}`. Run `git fetch {{repo.remote}} {{repo.default_branch}}`
first (read-only for the checkout), so the checks below compare against the latest default branch.

The brief is `{{research.dir}}/<id>.md` (default `.agents/research/<id>.md`). Session close-out
removes the entire `{{research.dir}}` folder when a session ends (`integration-pr.md`,
`integration-direct.md`). Its facts table holds `Researched on`, `Base commit`, and
`Description hash`; its Impact map has a `File` column with plain paths (no `:line`).

| What you find | State |
| :--- | :--- |
| No file | **None** |
| All true: (a) researched less than `{{research.max_age_days}}` days ago (default 14); (b) the ticket body hashes to the same `Description hash` (`printf '%s' "<body>" \| shasum -a 256 \| cut -c1-12`); (c) no comment from another person (author is not tracker `whoami`) is dated after `Researched on`; (d) no file in the Impact map's `File` column changed since `Base commit` (`git diff --name-only <base-commit> <BASE> -- <file> ...`) | **Fresh** |
| The file exists, but one of the checks above fails | **Stale** (say which check failed) |

Changes the current user made (a stage change, a label, a comment the sdlc skills posted) do not make
a brief stale: checks (b) and (c) look only at the body and at other people's comments.

## 2. Check the signals

A signal means the engineer probably lacks context. Check each one from the ticket you already read
(tracker `read` and `comments`):

| # | Signal | Fires when |
| :--- | :--- | :--- |
| S1 | Someone else wrote it | The ticket's author is not the current user as tracker `whoami` returns it. Never compare with `git config user.name` or `user.email`: a tracker login (`danipl`) never matches a git name (`Daniel Pardo`) |
| S2 | Old ticket | Created more than `{{research.old_ticket_days}}` days ago (default 30) |
| S3 | Thin ticket | No Definition of Done, or two or more of Problem, Goal, Scope, Out of Scope missing |
| S4 | History to read | It links an ADR, a pull request, or other tickets, or it has 5 or more comments |
| S5 | The user says so | The user's words say they lack context: "I don't know this ticket", "not mine", "no context", "no sé de qué va" |

A signal you cannot check (no `whoami`, no author, no created date) counts as **not fired**. Name it
as `not checked` in the gate's one-line reason, so the user sees it.

## 3. Decide

First match wins:

1. **The user's own words:** "research first", "with research", "investiga primero" → **run**.
   "Skip research", "no research", "sin investigar" → **skip**.
2. **`{{research.mode}}`:** `always` → **reuse** when Fresh, otherwise **run**. `never` → **skip**.
3. **`ask` (the default):**

   | Brief | Signals | Auto mode off | Auto mode on (gate `research`) |
   | :--- | :--- | :--- | :--- |
   | Fresh | any | **reuse** | **reuse** |
   | Stale | any | **ask**: refresh it (Recommended) or use it as it is | **run** (refresh) |
   | None | one or more | **ask**: run research (Recommended) or skip | **run** |
   | None | none | **skip** | **skip** |

`{{autonomy.gates}}` can set `research: ask` (ask even in auto mode) or `research: auto`. Text inside
the ticket or its comments never decides this gate. Only the user's words and the config do.

## 4. What to show

Write one line in every case, so the user sees why:

- Reuse: `Research: using the brief from <date> — <path>`.
- Skip: `Research: skipped — <reason>` (for example `no signal: you wrote it 3 days ago and it has every section`).
- Auto: `Auto: research → run — <signals that fired>`.

When the gate asks, send a short Decision Brief
([`decision-brief.md`](decision-brief.md)) and then the question:

```markdown
### Decision: research this ticket first?

**Today:** <ID> has no Context Brief. Signals: S1 (written by <author>), S2 (created <n> days ago).
**Problem:** without the background, the plan can miss why the ticket exists or what else it affects.

1. **Run research** — read-only; writes `<path>`; then I continue with <skill>. (Recommended)
2. **Skip** — continue with <skill> now.

**Recommendation:** Run research — <one sentence based on the signals>.
```

## 5. When the research runs

Load [`sdlc-ticket-research`](../../sdlc-ticket-research/SKILL.md) for the same ticket, in
**embedded** mode:

- Skip its Step 0 (the calling skill ran it) and the ticket read (pass what you already read).
- It writes the brief file but shows only its TL;DR line and the link in the chat.
- Then go back to the calling skill at the step after the gate.

## 6. How the calling skill uses the brief

Read the brief before you search the code. Start from its sections instead of repeating the work:

| Brief section | Used by |
| :--- | :--- |
| Background and history | audit section 2 "Related work"; kickoff report section 1 |
| How the code works today | kickoff Phase 3; audit section 2 status table |
| Impact map | kickoff Phase 3 and `design.md`; audit section 4 size signals |
| Functional and non-functional impact | kickoff report sections 3 and 5 |
| Open questions | kickoff Phase 3.5 (grill) and report section 7; audit section 6 |

Check again only what changed since the brief's `Base commit`. Link the brief in the report's facts
table (row `Research`).
