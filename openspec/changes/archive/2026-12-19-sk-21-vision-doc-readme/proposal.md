# Proposal

skip_specs: true — documentation and images only. No skill behavior changes, so there are no delta specs.

## Why

[SK-21](https://github.com/danipl/sdlc-skills/issues/21), part of epic [SK-19](https://github.com/danipl/sdlc-skills/issues/19).
A visitor reads only the README first screen. Today the banner, the tagline, and the diagram show a
straight line of steps. None of them says that the AI executes while the human defines the question
and evaluates the result. The reasons behind the gates are written nowhere.

## What Changes

- New `docs/VISION.md`, the single source of the vision: the three parts (Define, Execute, Evaluate),
  why the human owns Define and Evaluate, what a gate and a critical decision are, a table of which
  skill serves which part and which gates it guards, one example run, and what the project is not.
- README tagline: "AI executes. You define and you evaluate."
- README "Why" section rewritten around the three parts, 5 to 8 lines, with a link to `docs/VISION.md`.
- README diagram: three lanes (Define, Execute, Evaluate) with every skill inside and the gates on the
  lane borders.
- Banners `.github/assets/banner-light.svg` and `banner-dark.svg`: three groups with the seven steps
  under them and the gates marked. Both files change in one commit, with the same text.
- `AGENTS.md` links to `docs/VISION.md`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None.

## Impact

- Files: `docs/VISION.md`, `README.md`, `.github/assets/banner-light.svg`, `.github/assets/banner-dark.svg`, `AGENTS.md`.
- Builds on [SK-20](https://github.com/danipl/sdlc-skills/issues/20): `AGENTS.md` exists after it lands.
- Out of scope: skill text (SK-22, SK-23); the Install, Configuration, and triage sections of the README.
