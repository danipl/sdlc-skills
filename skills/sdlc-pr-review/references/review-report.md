# PR Review — Report Template, Triage Record & Close-out

## 1. Chat & PR review report

Lint with `output_lint.py --kind report` and send verbatim starting on line 1 with `# Branch Review:` (never print `Config: ready`, `Report linted PASS`, `working tree is clean`, or any other line before `#`). For the chat report, omit optional analysis sections that do not apply instead of printing `N/A`; keep `TL;DR`, required facts, `## Decisions`, and the final `Next step` line. PR review bodies and machine records keep their existing formats.

```markdown
# Branch Review: [<ID>] <Title> — <APPROVED | APPROVED WITH SUGGESTIONS | REQUEST CHANGES> (Round <k>)

> **TL;DR** — <DONE | NEEDS YOUR DECISION | BLOCKED>: <one sentence>. **You need to:** <one action, or "nothing">.

**Ticket:** [<ID>](<ID-URL>) · **Target:** `<branch>` -> `{{repo.default_branch}}` (<PR [#<pr>](<url>) | no PR>) · `<N>` files, +<ins>/-<del>
**Checks:** Static <PASS/FAIL> · Gate <PASS/FAIL> · i18n <PASS/FAIL/N/A> · OpenSpec <PASS/FAIL> · Invariants <PASS/FAIL> · CI <PASS/FAIL/N/A>

## Blockers (<N>)
1. **[BLOCKER-1] <Short title>** — `path/file:10-20`
   - **What:** <observed fact>.
   - **Why it matters:** <concrete impact>.
   - **Fix:** <exact change>.

## Suggestions (<N>)
1. **[SUGGESTION-1] <Short title>** — `path/file:30`
   - **What:** ... **Why it matters:** ... **Fix:** ...

_(re-reviews only: previous-round status per finding: FIXED / STILL OPEN)_

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| <one line each; with none, write only `N/A — no decisions`> | <You / Agent / Agent (auto) / Deferred> | <file or section> |

**Next step:** <one concrete step>.
```

- Findings > 0: in `direct` mode write full review to `$SCRATCH/review-<id>.md`; in `pr` mode (gate `review.post`) post via `pr-review` (`--request-changes`, `--comment`, or `--approve`; fallback to `pr-comment` if self-approval is refused).
- Remote channel (`{{communication.channels}}`): send only TL;DR, counts, and link.

## 2. Machine review record (for `sdlc-pr-triage`, every round)

`<head>` = full `git rev-parse HEAD` of the reviewed checkout:
```json
{"schema": "review/v1", "verdict": "APPROVED", "head_sha": "<head>", "blockers": 0, "suggestions": 1, "round": 2}
```
- Write to `$SCRATCH/review-<id>.json` (or `<triage-folder>/review.json` when called by `sdlc-pr-triage` in embedded mode).
- In `pr` mode, end the posted review/comment body with this exact last line (even on clean APPROVED):
  `<!-- sdlc:review:v1 {"verdict":"APPROVED","head_sha":"<head>","blockers":0,"suggestions":1,"round":2} -->`
- Valid only for `head_sha` (or an archive-only commit under the OpenSpec root).

## 3. Close-out (gate `land`)

Run when verdict is `APPROVED` (or `APPROVED WITH SUGGESTIONS` accepted by user) and user says `"close the session"`, `"close it"`, `"the work is finished"`, `"merge it"`, or synonyms (or auto mode passes `land` on clean `APPROVED`).
Follow the **Session close-out** section in `integration-pr.md` or `integration-direct.md`: tear down checkout-owned test stack via `stack_stop.py` (keeping `foreign_work`), delete `{{research.dir}}`, perform state-aware publish or land (archive OpenSpec change, lint landing title with `output_lint.py --kind commit --landing`, merge PR or squash-commit to default branch, run `close-done` on related tickets), auto-close the parent epic when zero open subtasks remain, and emit the landing report. In auto mode, `land` reuses the `integration-pr.md` ready/draft recommendation unless an explicit `ask` override or `no_clear_recommendation` applies.
