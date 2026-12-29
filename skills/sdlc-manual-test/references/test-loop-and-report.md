# Manual Test — Env Card, Check Loop, Fixes & Summary

## 1. Phase 2: Environment card

Read `$M/env-ready.out` last line:
- `RESULT READY` -> run `{{manual_test.seed}}` if checks need seed data (verify read-only), then show Environment card + Check 1 in the same message.
- `RESULT NEEDS_DECISION` -> show `DECISION` with recommendation; on yes run `ON_YES` and retry `env_ready.py`, on no stop `BLOCKED`.
- `RESULT FAIL` (branch build error) -> record **Blocker** bug with logs, skip loop, go to Phase 4.
- `RESULT FAIL` (env cause: port/tool/`.env`) -> fix if safe (max 2 retries), else `BLOCKED`.

```markdown
### Environment ready (<setup s> s: <actions or "nothing to do">)
**App:** <main URL>
**Other URLs:** <name — URL>
**Logs (last 80 lines):** `tail -n 80 "<log path>"`
<tips from manual_test.tips>
Reply `help:` at any time: I can inspect logs or browser state for you.
```

## 2. Phase 3: Check loop (one check per message)

Pre-check read-only (URL, seed data, element) before sending:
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

On `done`, gather read-only evidence (logs, browser console/network/page) and send:
```markdown
### Check <k> of <N> · <short title> — results
| # | Step | Expected | What I saw | Result |
| :--- | :--- | :--- | :--- | :--- |
| 1 | <step> | <expected> | <evidence or "visual check"> | ✅ / ❌ / ❓ |

**Did the check go well?** `pass:` · `bug:` <what is wrong> · `improvement:` <idea> · `help:` <need>
```

After each answer: assign outcome (`pass`/`fail`/`bug`/`skip`) and severity (**Blocker**/**Major**/**Minor**) yourself, update report file immediately, and log unrelated issues under "Observed, not caused by this change". Verdict: any open Blocker/Major -> **not ready**; only Minor/improvements -> **ready with notes**; nothing open -> **ready**.

## 3. Phase 4–6: Gate, follow-up tickets & in-session fixes

- If all passed with no notes/improvements -> go to Phase 7.
- Otherwise sort every item:
  - **Fix in this session** (in scope, small/medium, or any in-scope Blocker) -> Phase 6.
  - **Follow-up task in change** (in scope, too big/risky now) -> Phase 5 (`openspec-update-change` or subtask).
  - **Separate ticket** (out of scope, medium/big) -> Phase 5 (create automatically via `sdlc-ticket-create` with repro/expected/observed/severity/URLs).
  - **Off-topic quick win** -> Phase 5 (ask without blocking Phase 6).
- **Phase 6:** confirm not on `{{repo.default_branch}}`, write failing test if possible, fix, commit (`{{repo.commit_pattern}}`, split by `{{rules.commit_groups}}`), run verification gate (never push), re-run `env_ready.py --ticket <ID>`, and re-run affected checks via Phase 3.

## 4. Phase 7: Final summary

Lint with `output_lint.py --kind report` before sending. Save full version to the report file. For the final chat report, omit optional analysis sections that do not apply instead of printing `N/A`; keep `TL;DR`, required facts, `## Decisions`, and the final `Next step` line.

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

In manual mode (or when an explicit `autonomy.gates` `ask` override applies), ask 2 plain-text `yes · no` questions: (1) post short summary comment to ticket (`ticket.update`, Recommended: post it); (2) keep or stop local stack (`python3 -I <S>/stack_stop.py`; Recommended: keep if fixing next, stop if landing next). In auto mode, apply those existing recommendations without asking and record `Auto: ticket.update -> <choice> — <reason>` and `Auto: manual_test -> <choice> — <reason>`. Per-check `done`/`pass:`/`bug:`/`improvement:`/`help:` developer answers remain required; never invent a pass result.
