# Tracker adapter — GitHub Issues

Used when `tracker.type: github`. Implements the operations in `tracker-contract.md`. Values come from `.agents/sdlc.yaml`:
`G = tracker.github`, repo `R = {{G.repo}}` (default `{{repo.slug}}`), prefix `P = {{tracker.key_prefix}}`.

## Ticket ids

A ticket id is `P-<n>` (for example `CD-12`). It means issue `#12` in `R`. Use the full id in branch
names, commits, change names, and reports, and link it as `https://github.com/R/issues/<n>`.
Accept `#12` from the user as the same ticket.

## Tools

Use the `gh` CLI (or a GitHub MCP server when it is loaded). Always pass `--repo R`.
Write long bodies to a file first (`$SCRATCH/body.md`) so quotes and code blocks stay intact.

## Operations

| Operation | Command |
| :--- | :--- |
| `read` | `gh issue view <n> --repo R --json number,title,body,labels,state,assignees,milestone,url,author,createdAt,updatedAt` |
| `comments` | `gh issue view <n> --repo R --comments` |
| `whoami` | `gh api user --jq .login` |
| `children` (epic → subtasks) | `gh api repos/R/issues/<n>/sub_issues --jq '.[] \| {number,title,state,labels:[.labels[].name]}'` — also read the epic body's task list for subtasks not linked yet |
| `parent` | `gh api repos/R/issues/<n>/parent --jq '{number,title,state}' 2>/dev/null` — also look for `Part of #<m>` in the body |
| `search` | `gh issue list --repo R --state all --search "<words>" --json number,title,state,labels` |
| `list-epics` | `gh issue list --repo R --label "{{G.epic_label}}" --state all --json number,title` |
| `create` | `gh issue create --repo R --title "<t>" --body-file <file> --label <type label> [--label {{G.epic_label}}]` (prints the URL) |
| `edit` | `gh issue edit <n> --repo R --body-file <file> [--title …] [--add-label X] [--remove-label Y]` |
| `comment` | `gh issue comment <n> --repo R --body-file <file>` |
| `set-stage <stage>` | see "Stages" below |
| `close-done` | remove every stage label, then `gh issue close <n> --repo R --reason completed` |
| `close-not-planned` | comment the reason first (`Duplicate of #<m>` for duplicates), then `gh issue close <n> --repo R --reason "not planned"` |
| `link-child` | see "Sub-issues" below |
| `unassign` | `gh issue edit <n> --repo R --remove-assignee @me` |
| `read-adr` | `adr.location: repo` → read the Markdown file under `{{adr.path}}` |

### Sub-issues (`link-child`), when `use_sub_issues: true`

```bash
CHILD_ID=$(gh api repos/R/issues/<child-n> --jq .id)          # numeric id, not the number
gh api -X POST repos/R/issues/<epic-n>/sub_issues -F sub_issue_id="$CHILD_ID"
gh api repos/R/issues/<epic-n>/sub_issues --jq '.[].number'    # verify
```

Always also keep a task list in the epic body (`- [ ] #<n> <title>`) and `Part of #<epic-n>` in each
subtask body, so the link is visible outside the sub-issues widget. When sub-issues are not
available, the task list and `Part of` lines are the only link.

## Fields

GitHub has no custom fields. Map them like this:

| Concept | Mapping |
| :--- | :--- |
| Type (feature / bug / task / docs) | label from `type_labels`; always set at least one (default: the `feature` label) |
| Priority | label from `priority_labels` (skip when empty) |
| Epic | label `epic_label`, title `[Epic] <Code> — <Title>` |
| Stage | `stage_mode: labels` → labels in `stage_labels` (empty = no label). `project` → Projects v2 Status. `none` → open / closed only |
| Assignee | never set when `{{tracker.keep_unassigned}}` |
| ADR | `adr.location: repo` → Markdown file under `{{adr.path}}`; `tracker` is not supported on GitHub |

## Stages (`set-stage`)

**`stage_mode: labels`:** remove every other non-empty label in `stage_labels`, then add the label of
the new stage (when it is not empty):

```bash
gh issue edit <n> --repo R --remove-label "<other stage labels>" --add-label "<new stage label>"
```

A missing label makes `--remove-label` fail: remove labels one by one and ignore "not found".

**`stage_mode: project`:**

```bash
gh project item-list <number> --owner <owner> --format json --limit 500 \
  | jq '.items[] | select(.content.number==<n>) | .id'
gh project field-list <number> --owner <owner> --format json   # Status field id + option ids
gh project item-edit --id <item-id> --project-id <project-node-id> \
  --field-id <status-field-id> --single-select-option-id <option-id>
```

## Stage moments

| Moment | Stage |
| :--- | :--- |
| New ticket | `backlog` |
| Kickoff approved / epic proposal accepted | `in_progress` |
| PR opened, or every task ticked and final review starts (direct mode) | `review` |
| PR merged, or squash commit pushed (direct mode) | `close-done` (the `{{repo.closes_pattern}}` line usually closes it; verify and close by hand if needed) |
