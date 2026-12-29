# SDLC Config — Setup, Update, Doctor, and Triage Setup

## 1. Setup workflow (read-only until `config.write` approval)

1. **Detect from repo root:**
   - `repo.slug`, `repo.host`: `git remote get-url origin` (`github.com` -> `github`, GitLab -> `gitlab`, else `other`).
   - `repo.default_branch`: `git symbolic-ref refs/remotes/origin/HEAD` (fallback `main`).
   - `repo.integration`: merged PRs (`merged-prs`) -> `pr`; direct squash commits on default branch with no PRs -> `direct`; `AGENTS.md` wins.
   - Branch/commit patterns: `git branch -a`, `git log --oneline -50`.
   - `openspec.*`: `openspec context --json`, `openspec/config.yaml`.
   - `layers`, `commands.*`, `delegates` (`.claude/agents/*.md`), `rules.*` (root + nested `AGENTS.md`, `paired_files`, `commit_groups`), `ui.*`, `i18n.*`, `manual_test.*`, `release.*`, `communication.standard`.
   - Agent files: verify `AGENTS.md` is the rules source and provider files (`CLAUDE.md`, `GEMINI.md`, `.cursor/rules/*`, etc.) only point to it; note any rule drift.
2. **Tracker (always confirm):** check loaded MCP servers, links in `README.md`/`AGENTS.md`, ticket keys in git log, `gh`/`glab` issues, and auth status. Ask one question with evidence-backed options (`(Recommended)` first, plus "Something else" and "No tracker"). Fill tracker fields from the tool (`gh label list`, `glab label list`, Jira/Linear/YouTrack metadata) and ask only what could not be read.
3. **Agent files:** if rules live in a provider file or `AGENTS.md` is missing, propose moving rules into `AGENTS.md` and leaving a pointer (show diff, wait for approval, never delete a rule).
4. **Ask remaining unknowns** one question at a time with `**Recommendation:**` (integration mode, epic delivery topology `single_pr` vs `stacked_prs` in `pr` mode, ADR location, release mode, autonomy defaults + `critical_extra`).
5. **Propose (gate `config.write`):** show full YAML (from `references/sdlc.template.yaml`, omitting defaults) + key/value/evidence table. End with `**Recommendation:** write it — <reason>`.
6. **Write & verify:** after approval, write `.agents/sdlc.yaml`, run `python3 -I <config>/scripts/sdlc_config.py ready` (add `--skill <calling>` on handoff) until `RESULT READY`, run one read-only tracker `read`, then run Doctor (section 3). Do not commit unless asked.
7. **Report (`# SDLC Config: <project name>`):** TL;DR `DONE`, facts table (`Tracker`, `Code host`, `Agent rules`, `Repo`, `OpenSpec`, `Commands`, `Manual test`, `Release`, `Tools`), `## Decisions`, `**Next step:**`. For chat reports, omit optional analysis sections that do not apply instead of printing `N/A`; keep required facts and the final line.

## 2. Update workflow

When `.agents/sdlc.yaml` exists (or another skill handed off missing keys): show the diff of only the keys to change, wait for approval (gate `config.write`), write, and verify `sdlc_config.py ready [--skill <calling>]` prints `RESULT READY`.

## 3. Doctor

1. Run `python3 -I <config>/scripts/doctor.py` (read-only).
2. Confirm `AGENT` rows yourself (check loaded MCP servers in your tool list).
3. Emit `# SDLC Doctor: <project>` report (TL;DR, tool table grouped by Install / Log in / Start / Nothing to do, `## Decisions`, `**Next step:**`).
4. **Install only with yes, one tool at a time** (critical `foreign_work`, never passed by auto mode). Re-run `doctor.py` after each install.
5. **Logins & secrets belong to the user:** print exact login commands (`gh auth login`, `glab auth login`, `acli jira auth login --web`) or token env var names; never handle tokens in chat or files.
6. **`NOT_RUNNING` services (e.g. Docker):** tell the user or start only with yes.

## 4. PR triage setup

Writes only the `triage` section of `.agents/sdlc.yaml` (never CI files, host settings, or tokens).
1. Check base: `github`/`gitlab` require `repo.integration: pr`; `other` requires CI context file + action list.
2. Detect paths (`security`, `migrations`, `public_api`, `infra`, `ci_config`, `business_critical`), `reviewers` (CODEOWNERS), and `max_files`/`max_lines` (median of last 30 merged PRs or 20/400).
3. Ask only unknowns: business rules, `triage.identities`, `triage.ignore_checks`.
4. Propose `triage` with `enabled: true`, `auto_merge: false` (shadow mode). Gate `config.write`.
5. Write, verify `sdlc_config.py ready --skill sdlc-pr-triage`, print host checklist from `triage-ci.md` section 7, run `doctor.py`.
6. **Turning on auto merge later:** require doctor triage rows `OK`, show shadow-mode results, ask via Decision Brief (critical `rules_change`), then open a PR for `auto_merge: true`.
