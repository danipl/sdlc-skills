# `wild-frontend-designer`

Live, screen-by-screen visual UI polish session that triages each request (quick UI edit now vs ticket via `sdlc-ticket-create`), builds with design-system tokens, verifies at every breakpoint, promotes loved patterns, and finishes with one umbrella ticket and one landing.

| Field | Value |
| :--- | :--- |
| **Part** | Execute, Evaluate |
| **Guards** | `ticket.create`, `land` |
| **Triggers** | `wild frontend`, `visual review`, `design session`, `polish the UI`, `I will go over the screens proposing changes`, `revisión visual`, `vamos a pulir pantallas`, `/wild-frontend-designer` |
| **Source** | [`SKILL.md`](../../skills/wild-frontend-designer/SKILL.md) · [`promotion-and-closeout.md`](../../skills/wild-frontend-designer/references/promotion-and-closeout.md) |

## Goals delivered

```text
Goals delivered by wild-frontend-designer:
- Set up a clean feature/visual-review branch, start the local stack in the background, open the app, and log session work outside tracked files.
- Triage each live request into either a quick in-session UI edit or a separate ticket (no code) via sdlc-ticket-create when scope/risk is too wide.
- Implement UI changes strictly with design-system tokens, shared components, i18n keys, and accessibility/invariant guards.
- Verify every edit with UI typecheck + lint and live browser checks across affected breakpoints (smallest + largest on layout changes).
- Promote loved designs into shared components + a single session OpenSpec change, and capture standing UI rules (offering AGENTS.md updates via sdlc-config).
- Wrap up with one umbrella ticket, renamed branch/OpenSpec change, scoped commit (excluding pre-existing WIP), landing gate, and final summary report.
```

## Structured output

### Phase 2 — Short change report (after each live edit)

```text
<One sentence: visible change>. It's live at <URL> (<screen>, <how to reach it>).
**What changed** (`File`, ...): <3-6 user-visible bullets>
<Checks: typecheck/lint PASS. Widths checked: ... Skipped: ...>
Which screen is next?
```

### Session log (`$(git rev-parse --absolute-git-dir)/visual-review/log.md`)

```text
Sections tracked during the session:
- Done in session
- Tickets created
- Promoted patterns
- Known gaps
- Pre-existing local changes
```

### Phase 3 — Final Visual Review report

```markdown
# Visual Review: [<ID>] <screens>

> **TL;DR** — DONE: <one sentence summarizing screens polished and landing>. **You need to:** <one action, or "nothing">.

| Field | Value |
| :--- | :--- |
| **Umbrella ticket** | [<ID>](<ID-URL>) |
| **Landing** | PR [#<pr>](<url>) / `<short-sha>` |
| **Checks** | <verification gate + openspec validate results> |
| **Excluded files** | <pre-existing local changes or none> |
| **Tickets created** | <IDs or none> |
| **Known gaps** | <list or none> |

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| <one line each; with none, write only `N/A — no decisions`> | <You / Agent / Agent (auto) / Deferred> | <file or section> |

**Next step:** <one concrete action>.
```

## Workflow & gates

- **Phase 1 — Setup:** branch `feature/visual-review`, run `../sdlc-manual-test/scripts/env_ready.py`, open app, read UI rules/theme/components, show app URL + users/tabs + project facts.
- **Phase 2 — Review loop:** one request at a time; quick edits use tokens/i18n/a11y and get browser-verified; wide requests become tickets via `sdlc-ticket-create`.
- **Phases 2.5–2.6:** promote loved patterns into shared components + one OpenSpec change; save standing UI rules (`rules_change` always asks before editing `AGENTS.md`).
- **Phase 3 — Close-out (`land`):** full checks -> umbrella ticket -> rename branch & OpenSpec change -> commit (excluding pre-existing WIP) -> archive (now in `direct`, at merge in `pr`) -> ask once to land -> comment related tickets -> emit linted `# Visual Review:`.
