# SDLC Output Standard

Every output of every `sdlc-*` skill follows this file: chat reports, step messages, tickets, specs,
commit messages, PR bodies, review comments, release notes, and report files. The same kind of output
always has the same shape, whichever skill wrote it. The reader should recognize it at a glance and
find the answer in 10 seconds.

Readers are often not native English speakers. Write for a smart person who joined the project today.

`scripts/output_lint.py` checks most of these rules (section 9). A project may add rules in
`{{communication.*}}`, and may point `{{communication.standard}}` to its own extra rules (for example a
section of `AGENTS.md`); those add to this file and never remove from it.

---

## 1. Output kinds

| Kind | Examples | Shape |
| :--- | :--- | :--- |
| **Report** | the end of a skill phase: kickoff analysis, review, audit, epic report, release report | section 2 |
| **Step message** | one step of a loop: a manual-test check, a grill question, a wild-frontend change report | short; no TL;DR; ends with what the user should reply |
| **Artifact** | ticket body, OpenSpec files, ADR, PR / MR body, release notes, ticket comment | its own template from the skill; sections 4–7 apply |
| **Commit message** | ticket-branch commits, squash commits | section 8 |

---

## 2. Report skeleton

```markdown
# <Report type>: [<ID>] <Title>

> **TL;DR** — <STATUS>: <what happened, one sentence>. **You need to:** <one action, or "nothing">.

| Field | Value |
| :--- | :--- |
| <the 3–8 facts the reader needs first> | |

## <Section 1 of this report type>
...

## Decided in auto mode            (only when auto mode decided something)
## Critical decisions asked        (only when there were any)

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| <one line each> | <You / Agent / Agent (auto) / Deferred> | <file or section> |

**Next step:** <one concrete action>.
```

A report that waits for the user ends instead with a decision block:

```markdown
1. **<Option>** — <what happens>. (Recommended)
2. **<Option>** — <what happens>.

**Recommendation:** <option> — <reason, one sentence, based on the evidence above>.
```

Rules:
- **Title:** `# <Report type>: [<ID>] <Title>`. Without a ticket: `# <Report type>: <Subject>`. Report
  types are nouns in Title Case: `Ticket Analysis`, `Branch Review`, `Ticket Audit`, `Manual Test`,
  `Release Published`, …
- **STATUS** is exactly one of: `DONE`, `NEEDS YOUR DECISION`, `BLOCKED`, `FAILED`, `IN PROGRESS`.
  A verdict of the skill (KEEP, APPROVED, READY WITH NOTES, …) comes right after the colon:
  `> **TL;DR** — NEEDS YOUR DECISION: KEEP and SINGLE TICKET, because …`.
- **You need to:** one action the reader must take, or `nothing`. Never two actions.
- **Decisions:** every report has a `## Decisions` section before its last line (before the
  decision block, when the report ends with one). One row per decision: what the user decided
  (`You`), what the agent decided (`Agent`, or `Agent (auto)` when auto mode passed a gate), and what
  is still open (`Deferred`). With no decisions, write only `N/A — no decisions` under the heading.
  `output_lint.py --kind report` fails a report without it.
- **Last line:** `**Next step:** …` or `**Recommendation:** …`. Nothing after it: no offers, no
  "let me know", no summary of the summary.
- **Section order:** keep required sections in the skill's template order. Omit an optional analysis
  section when it does not apply; do not print its heading or an `N/A` placeholder. Keep `TL;DR`,
  required facts, `## Decisions`, and the final `Next step` or `Recommendation` line. This omission
  rule applies to chat reports only; ticket and PR bodies keep their existing format.
- **Remote channel** (`{{communication.channels}}`): send only the TL;DR line, the key numbers, and
  the link.

---

## 3. Plain English

- Short sentences: about 20 words, never more than 30. One idea per sentence. Active voice.
<!-- lint-off -->
- Common words: "use" not "utilize", "check" not "validate the integrity of", "start" not "commence".
- Explain each project or technical term the first time, in a few words:
  "drift (the code no longer matches what the ticket says)".
<!-- lint-on -->
- Keep articles and connectors (a, the, because, so, but). Fragments only in tables.
- No idioms, no metaphors, no culture-specific references, no jokes.
- Numbers instead of adjectives: "3 of 12 files", "214 passed, 0 failed", not "most files", "tests look good".
- Name things exactly: paths with line (`server/src/room.rs:42`), ticket ids as links, commands in
  backticks. Never "some files", "a few issues", "various places".

---

## 4. No AI slop

<!-- lint-off -->
**Banned words** (the linter flags them): delve, leverage, utilize, robust, seamless, seamlessly,
comprehensive, crucial, pivotal, holistic, streamline, cutting-edge, state-of-the-art, game-changer,
best-in-class, world-class, empower, elevate, unlock, unleash, embark, realm, tapestry, vibrant, synergy, paradigm, meticulous, meticulously, intricate, foster, bolster, showcase,
testament, ever-evolving, effortless, effortlessly, supercharge, revolutionize.

**Banned phrases:** "it's worth noting", "it is important to note", "under the hood", "out of the
box", "at the end of the day", "moving forward", "going forward", "dive into", "deep dive",
"in today's", "in today's landscape", "embark on a journey", "on this journey", "navigate the complexities", "rest assured", "I hope this helps", "great question",
"let me know if", "feel free to", "happy to help", "as an AI", "in conclusion", "to summarize",
"without further ado", "I have successfully", "successfully completed".
<!-- lint-on -->

**Banned patterns:**
- **Openers and closers:** no "Sure!", "Certainly!", "Great, …", no closing offer or recap after the
  last line.
- **Hype and self-praise:** no "perfect", "flawless", "elegant solution", "this greatly improves".
  Say what changed and the measured effect.
- **Unverified claims:** never "should work", "looks good", "seems fine" for something you could run.
  Say what you ran and what it printed, or say "not checked".
- **Over-hedging:** no "might possibly", "could potentially", "it may be the case that". When unsure,
  say once what you do not know and how to find out.
- **Decoration:** no emoji (only ✅ ❌ ❓ ⚠️ in result tables), no exclamation marks, no ALL CAPS
  outside fixed status words, bold for labels and key terms only (not whole sentences).
- **Padding:** no restating the request, no "Here is the report:", no list of what you are about to
  say. Start with the TL;DR.
- **Bullet soup:** facts go in tables; reasoning goes in short paragraphs; lists are for steps and
  for items of the same kind.

---

## 5. Human-friendly feedback

Applies to review findings, bug reports, audit problems, manual-test results, and feedback verdicts.

- **One finding = one item** with four parts, in this order:
  1. **What** — the observed fact, with the location (`file:line`, screen, URL, command output).
  2. **Why it matters** — who is affected and how, in concrete terms ("a player sees another
     player's hand", "the build fails on CI").
  3. **Fix** — the exact change, or two options with a recommendation.
  4. **Severity** — the skill's scale (BLOCKER / SUGGESTION, Blocker / Major / Minor).
- **Describe the code, not the person.** "This query has no `studio_id` filter", not "you forgot".
- **Order by severity**, most severe first. Group repeated cases into one item with all locations.
- **No praise padding.** Mention what is correct only when it helps a decision ("the migration is
  reversible, so rolling back is safe").
- **Disagree with evidence.** When rejecting a suggestion, give the file, spec, or rule that
  contradicts it, in one or two sentences.
- **Respect the reader's time.** If there is nothing to fix, say so in one line.

---

## 6. Questions and decisions

- Never ask a bare question. Every question, option list, or approval gate ends with
  `**Recommendation:** <option> — <reason>`.
- Options are numbered; the recommended one says `(Recommended)`.
- A design decision uses the [Decision Brief](decision-brief.md).
- If you have no basis to recommend, say why and what would let you decide.

---

## 7. Formatting conventions

| Thing | Format |
| :--- | :--- |
| Ticket | `[<ID>](<ID-URL>)` (title after it when useful) |
| File | `` `path/file.ext:42` `` (a link when the harness renders links) |
| Command | in backticks; a command to run goes in its own fenced `bash` block |
| URL | full: protocol, host, port, path |
| Date / time | `YYYY-MM-DD`, `HH:MM` (24 h) |
| Durations, counts | digits: `3 files`, `2 m 15 s` |
| Results | `PASS` / `FAIL` / `N/A`; in check tables ✅ ❌ ❓ |
| Tables | when there are 3 or more facts of the same kind; first column is the key |

## Language

- Converse in the user's language.
- Artifacts (tickets, specs, ADRs, code, commits, PRs, report files) use
  `{{project.artifact_language}}` (default English).

---

## 8. Commit messages

- Subject: `{{repo.commit_pattern}}` on ticket branches, `{{repo.squash_title_pattern}}` on the
  default branch. With squash merge the PR title is that landing subject, so it uses
  `{{repo.squash_title_pattern}}` too. Lint a landing subject with `--kind commit --landing`: under
  `release.mode: release_please` it must be Conventional (`feat(CD-12): Add x`), or Release Please
  leaves it out of the changelog.
- Imperative mood ("Add", "Fix", not "Added", "Fixes"), at most 72 characters, no final period.
- Body (optional): what and why, wrapped at 72, one bullet per area when there are several.
- No banned words, no emoji, no "This commit …".

---

## 9. Enforcement

1. **Every artifact and report file is linted before it is written or sent**: ticket bodies, PR
   bodies, release notes, ticket comments, report files, commit messages.
   ```bash
   python3 -I <config>/scripts/output_lint.py --kind report|artifact|commit|pr|ticket <file>
   ```
   A landing title (PR title or squash subject) adds `--landing` to `--kind commit` (section 8).
   A PR body uses `--kind pr`: it requires non-empty `Summary`, `Why`, `How`, `Design analysis`
   (with structured design evidence unless `N/A — <reason>`), `Non-functional impact`, and `How to
   review & test` sections ([`integration-pr.md`](integration-pr.md), "PR body"), and warns when
   prose outside code blocks mentions `sdlc-*` skill names or `OpenSpec` (respecting
   `communication.allow`). A ticket body uses `--kind ticket`: it requires non-empty `Problem`,
   `Goal`, `Scope`, `Out of Scope`, `Functional & Non-Functional Requirements`, `Technical Context`,
   and `Definition of Done` sections.
   Fix every `ERROR`, then lint again. Fix `WARN` lines unless there is a reason to keep them.
2. **Design Review:** `design.md` and the kickoff report section that summarizes it are also checked
   with `scripts/design_check.py` (see [`design-review.md`](design-review.md) section 5 and 8),
   including the optional blast radius analysis.
3. **Final chat reports** (the last report of a skill run): write them to `$SCRATCH/<skill>-report.md`,
   lint with `--kind report`, fix, then send. Never create `.scratch/` or temporary report files
   inside the git repository: when `$SCRATCH` is not set or cannot be written with a file tool,
   write under `$TMPDIR` via the shell or pipe the report to `output_lint.py --kind report -` over
   stdin. The reply is the file and nothing else: its first character is the `#` of the title. Never
   add a line about the lint result, the working tree, or what you did before it; such a fact
   belongs inside the report.
4. **Step messages and short replies:** run the checklist below in your head before sending.

Checklist:
- [ ] Starts with the TL;DR (reports) and ends with `Next step` or `Recommendation`.
- [ ] Reports: has a `## Decisions` section (a table, or `N/A — no decisions`).
- [ ] Every claim has evidence or says "not checked".
- [ ] No banned word or phrase, no emoji outside result tables, no exclamation mark.
- [ ] No placeholder left (`<…>`, `{{…}}`).
- [ ] A new reader could act on it without a follow-up question.
