# Design

## Context

See `proposal.md` for the reason. This plan describes the code as it will be after
[SK-20](https://github.com/danipl/sdlc-skills/issues/20) lands: `AGENTS.md` exists and names the three
parts without a link. The README first screen today is the banner, the tagline "From idea to release:
one process for every AI coding agent session.", two paragraphs, and a one-line `flowchart LR`
(`README.md:46`). The banners are hand-written SVG files of 1280 by 420 pixels with seven pill-shaped
steps (`.github/assets/banner-light.svg`).

## Goals / Non-Goals

**Goals:**
- A new reader names Define, Execute, Evaluate from the README text above the first `##`, and says the
  human owns Define and Evaluate.
- `docs/VISION.md` is the one place with the full reasoning. Other files link to it.

**Non-Goals:**
- No skill text changes. The Part line in each SKILL.md is SK-22; it reuses the table below.

## Layers

| Layer | Change |
| :--- | :--- |
| SKILL | None |
| SCRIPT | None |
| CLI | None |
| TEST | None |
| INFRA | `.github/assets/banner-light.svg`, `banner-dark.svg` redrawn (images only) |
| DOCS | `docs/VISION.md` (new), `README.md` first screen, `AGENTS.md` link |

Paired files: the "Skill catalog" group (`README.md`, `skills/sdlc-config/SKILL.md`) is touched only
in the README first screen. The skill table does not change, so `skills/sdlc-config/SKILL.md` needs no
change. `test/check_skills.py` still checks that the README lists every skill.

Invariants: no skill text changes, so all three invariants stay true. `docs/VISION.md` describes the
method and names no single project, which keeps the first invariant (project-agnostic) true for docs.

## File changes

| File | Change |
| :--- | :--- |
| `docs/VISION.md` | New. Sections: The idea, The three parts, Gates and critical decisions, Which skill serves which part, An example run, What this is not |
| `README.md` | Tagline, the two paragraphs under the badges, the diagram, and "Why" (5 to 8 lines, link to `docs/VISION.md`) |
| `.github/assets/banner-light.svg`, `banner-dark.svg` | Three labeled groups (Define: Idea, Ticket, Plan; Execute: Code; Evaluate: Test, Review, Release), a gate mark between the groups, new subtitle with the tagline |
| `AGENTS.md` | The vision lines link to `docs/VISION.md` |

## Design Review

N/A — documentation and images only; no code path, interface, or state machine changes.

## Decisions

- **D1. Skill-to-part table.** This table goes into `docs/VISION.md`. SK-22 copies it into the Part
  line of each SKILL.md. Guards are gate ids from `skills/sdlc-config/references/autonomy.md`.

  | Skill | Part | Guards |
  | :--- | :--- | :--- |
  | `sdlc-config` | Define | `config.write` |
  | `sdlc-grill` | Define | `decision` |
  | `sdlc-ticket-create` | Define | `ticket.create` |
  | `sdlc-ticket-research` | Define | `research` |
  | `sdlc-ticket-audit` | Define | `ticket.update`, `research` |
  | `sdlc-ticket-kickoff` | Define, Execute | `research`, `decision`, `plan.approve`, `design.blast_radius`, `land` |
  | `sdlc-epic-delivery` | Define, Execute | `research`, `decision`, `plan.approve`, `land` |
  | `wild-frontend-designer` | Execute, Evaluate | `ticket.create`, `land` |
  | `sdlc-manual-test` | Evaluate | `manual_test`, `ticket.create`, `ticket.update` |
  | `sdlc-pr-review` | Evaluate | `review.post`, `land` |
  | `sdlc-pr-feedback` | Evaluate | `feedback.apply` |
  | `sdlc-pr-triage` | Evaluate | `review.post`, `triage.merge` |
  | `sdlc-release` | Evaluate | `release.publish` |

- **D2. Three lanes as Mermaid subgraphs.** The README diagram is a `flowchart LR` with three
  `subgraph` blocks (Define, Execute, Evaluate). Gates are labeled edges between the subgraphs
  ("you approve the plan", "you accept the result"). Mermaid renders on GitHub and stays text.
- **D3. Banners keep the size and colors.** 1280 by 420, same fonts and gradient. Only the layout of
  the steps and the text change, so the README `<picture>` tag stays the same.
- **D4. Fresh-reader test.** I run the agent half: a new agent session gets only the README text above
  the first `##`. The person half needs a human; the epic report lists it as not done.

## Risks / Trade-offs

- [Two banner files drift] → Both files are written from the same text in one commit. The task checks
  that every `<text>` string is the same in both.
- [Tagline too short to explain] → The "Why" section and `docs/VISION.md` carry the detail.
