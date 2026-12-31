# `sdlc-manual-test`

Guided, hands-on verification of a finished branch before landing. Prepares the local stack with `env_ready.py`, runs one check per changed behavior, gathers read-only DevTools/log evidence, files out-of-scope follow-ups, fixes in-scope bugs, and summarizes.

| Field | Value |
| :--- | :--- |
| **Part** | Evaluate |
| **Guards** | `manual_test`, `ticket.create`, `ticket.update` |
| **Triggers** | `walk me through testing`, `guide me through the checks`, `manual test`, `smoke test my branch`, `let me check it works`, `guíame para probar`, `prueba manual`, `/sdlc-manual-test` |
| **Source** | [`SKILL.md`](../../skills/sdlc-manual-test/SKILL.md) · [`test-loop-and-report.md`](../../skills/sdlc-manual-test/references/test-loop-and-report.md) |

## Goals delivered

```text
Goals delivered by sdlc-manual-test:
- Scope checks strictly to what the named ticket, epic, feature, or session actually changed (1 check per observable behavior).
- Prepare the local stack in the background using env_ready.py and seed needed test data read-only.
- Guide the developer one check at a time with pre-checked URLs/elements and collect read-only log/browser evidence on completion.
- Keep the developer in charge of pass/fail verdicts (never invent a pass result).
- Sort every finding after the loop: fix in-scope bugs on the branch (Phase 6), file out-of-scope medium/big tickets via sdlc-ticket-create (Phase 5), and re-run affected checks.
- Save a full linted summary report with verdict (READY TO LAND | READY WITH NOTES | NOT READY) and manage ticket-comment / stack-stop choices.
```

## Structured output

### Phase 2 — Environment card

```markdown
### Environment ready (<setup s> s: <actions or "nothing to do">)
**App:** <main URL>
**Other URLs:** <name — URL>
**Logs (last 80 lines):** `tail -n 80 "<log path>"`
<tips from manual_test.tips>
Reply `help:` at any time: I can inspect logs or browser state for you.
```

### Phase 3 — Check prompt & results table (one check per message)

```markdown
### Check <k> of <N> · <short title>
<1-2 plain sentences.>
**Steps:**
1. Open <full URL>
2. <exact action>
**Expected:**
- <what must happen>
**Reply:** `done` when finished · `help:` <what is wrong>
```

```markdown
### Check <k> of <N> · <short title> — results
| # | Step | Expected | What I saw | Result |
| :--- | :--- | :--- | :--- | :--- |
| 1 | <step> | <expected> | <evidence or "visual check"> | ✅ / ❌ / ❓ |

**Did the check go well?** `pass:` · `bug:` <what is wrong> · `improvement:` <idea> · `help:` <need>
```

### Phase 7 — Final Manual Test summary

```markdown
# Manual Test: [<ID>] <Title or scope>

> **TL;DR** — DONE: <READY TO LAND | READY WITH NOTES | NOT READY> — <P>/<M> checks passed · bugs: <b> Blocker, <j> Major, <n> Minor · <I> improvements. **You need to:** <one action>.

**Scorecard:** <P> passed · <F> failed · <B> bug · <S> skipped · setup <mm:ss> · total <mm:ss> · Base `<base>` -> `<branch>` · Report `<path>`
**Follow-up tickets (Phase 5):** <IDs or none> · **Fixed (Phase 6):** <commits or none> · **App:** <URL>

| # | Check | Outcome | Decision / Link |
| :--- | :--- | :--- | :--- |

**Bugs / Improvements / Observed (not caused by this change):** <tables or "None">
**Scope:** <scope line> · **Automated tests:** <cmd -> PASS/FAIL> · **Coverage gaps:** <list or none>

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| <one line each; with none, write only `N/A — no decisions`> | <You / Agent / Agent (auto) / Deferred> | <file or section> |

**Next step:** <return to sdlc-ticket-kickoff Phase 6 | land it | what blocks it>.
```

## Workflow & gates

- **Phase 0–1:** launch `scripts/env_ready.py` in background, resolve strict scope, build numbered check list.
- **Phase 2–3:** display Environment card, run plain-text check loop (no code edits during Phase 3), save progress after every reply.
- **Phase 4–6:** classify bugs/improvements, file out-of-scope tickets, fix in-scope bugs, re-run verification gate + `env_ready.py` + affected checks.
- **Phase 7:** emit linted final summary; ask (or apply existing recommendation in auto mode) whether to post summary comment to ticket and keep/stop local stack (`scripts/stack_stop.py`).
