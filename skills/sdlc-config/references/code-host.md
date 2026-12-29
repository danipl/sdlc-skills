# Code host — pull requests, CI, and releases

The code host is where the repository lives (`{{repo.host}}`). It is separate from the tracker: a
GitHub repository can use Jira tickets, a GitLab repository can use Linear tickets.

The skills name an **operation** from the table below. GitLab calls a pull request a **merge request
(MR)**; the skills say "PR" for both. `R` = `{{repo.slug}}`.

| Operation | `github` (`gh`) | `gitlab` (`glab`) |
| :--- | :--- | :--- |
| `pr-list <words>` | `gh pr list --repo R --state all --search "<words>" --json number,title,state,headRefName,url` | `glab mr list --repo R --all --search "<words>" --output json` |
| `pr-view` | `gh pr view <pr> --repo R --json number,title,body,state,headRefName,mergedAt,url` | `glab mr view <pr> --repo R --output json` |
| `pr-comments` | `gh pr view <pr> --repo R --comments` and `gh api repos/R/pulls/<pr>/comments` (line comments) | `glab mr view <pr> --repo R --comments` |
| `pr-create` | `gh pr create --repo R --base <base> --head <branch> --title "<t>" --body-file <file> [--draft]` (`<base>` defaults to `{{repo.default_branch}}`) | `glab mr create --repo R --target-branch <base> --source-branch <branch> --title "<t>" --description "$(cat <file>)" [--draft] --yes` (`<base>` defaults to `{{repo.default_branch}}`) |
| `pr-checks` | `gh pr checks <pr> --repo R [--watch]` | `glab ci status --repo R --branch <branch>` (or `glab ci view`) |
| `pr-review <verdict>` | `gh pr review <pr> --repo R --approve \| --request-changes \| --comment --body-file <file>` | approve: `glab mr approve <pr> --repo R`; request changes / comment: `glab mr note <pr> --repo R --message "$(cat <file>)"` |
| `pr-comment` | `gh pr comment <pr> --repo R --body-file <file>` | `glab mr note <pr> --repo R --message "$(cat <file>)"` |
| `pr-ready` | `gh pr ready <pr> --repo R` | `glab mr update <pr> --repo R --ready` |
| `pr-merge` | `gh pr merge <pr> --repo R --{{repo.merge_method}} [--subject "<title>"] [--delete-branch]`; squash: `--subject` always | `glab mr merge <pr> --repo R [--squash --squash-message "<title>"] [--remove-source-branch] --yes`; squash: `--squash-message` always |
| `runs-list` | `gh run list --repo R --limit 5` | `glab ci list --repo R` |
| `run-watch` | `gh run watch <id> --repo R --exit-status` | `glab ci view <pipeline-id> --repo R` (poll `glab ci get` until done) |
| `workflow-run <name> <input>` | `gh workflow run <name> --repo R -f <input>` | `glab ci run --repo R --branch {{repo.default_branch}} --variables-env <KEY>:<value>` |
| `release-create <tag> <notes>` | `gh release create <tag> --repo R --title "<tag>" --notes-file <file>` | `glab release create <tag> --repo R --name "<tag>" --notes-file <file>` |
| `release-view <tag>` | `gh release view <tag> --repo R --json tagName,url,publishedAt` | `glab release view <tag> --repo R` |
| `merged-prs` | `gh pr list --repo R --state merged --limit 5` | `glab mr list --repo R --merged` |

On a squash `pr-merge`, `<title>` is the PR title built from `{{repo.squash_title_pattern}}`
([`integration.md`](integration.md), "Commit titles"). Always pass it: without it, a title edited by
hand on the code host becomes the commit on the default branch.

### Operations for PR triage

`sdlc-pr-triage` runs these through its built-in adapter (`sdlc-pr-triage/scripts/triage_hosts.py`), so the agent does
not type them. They are listed here so each host's commands live in one place.

| Operation | `github` (`gh`) | `gitlab` (`glab`) |
| :--- | :--- | :--- |
| `pr-facts` | `gh pr view <pr> --repo R --json headRefOid,baseRefOid,author,isCrossRepository,isDraft,mergeable,labels,reviews`; `gh pr checks <pr> --repo R --required --json name,state,bucket`; review threads with `gh api graphql` | `glab api projects/<R encoded>/merge_requests/<pr>` and `.../approvals` |
| `pr-label` | `gh pr edit <pr> --repo R --add-label <l> --remove-label <l>` | `glab mr update <pr> -R R --label <l> --unlabel <l>` |
| `pr-request-reviewers` | `gh pr edit <pr> --repo R --add-reviewer <user or org/team>` | `glab mr update <pr> -R R --reviewer +<user>` |
| `commit-status` | `gh api -X POST repos/R/statuses/<sha> -f state=<s> -f context=<name> -f description=<d>` | `glab api -X POST projects/<R encoded>/statuses/<sha> -f state=<s> -f name=<name>` |
| `pr-approve` | `gh pr review <pr> --repo R --approve --body <text>` | `glab mr approve <pr> -R R --sha <sha>` |
| `pr-merge-pinned` | `gh pr merge <pr> --repo R --<method> --match-head-commit <sha> [--auto] [--delete-branch]` | `glab mr merge <pr> -R R --sha <sha> --yes [--squash] [--auto-merge] [--remove-source-branch]` |

The pinned merge fails when someone pushed after the triage. `act --dry-run` prints the exact
commands before anything runs; check them against `<cli> <command> --help` when the CLI version changes.

Run `<cli> <command> --help` before the first use of a write command in a session: flags change
between versions.

`repo.host: other` (Bitbucket, Gitea, Azure Repos, …): only `direct` integration is supported, and
release mode `tag` without the release step. Say so when a skill needs a PR operation. One exception:
`sdlc-pr-triage` works on any host in CI, with a PR context file and a host-neutral action list (see
its CI guide, [`triage-ci.md`](../../sdlc-pr-triage/references/triage-ci.md)).

Release Please (`release.mode: release_please`) is a GitHub app; on GitLab use `tag` or `workflow`.
