# AI Agent Prompt — format

Used at the end of every ticket body (`sdlc-ticket-create`) and every review report with findings
(`sdlc-pr-review`). It lets another agent session pick up the work without the conversation.

## Format rules (critical)

1. **Single fenced block:** the ENTIRE prompt is wrapped in ONE pair of ` ```markdown ` / ` ``` ` fences.
2. **No nested fences:** code, commands, and paths inside use **4-space indentation**, never inner
   triple backticks.
3. **Separator:** a `---` line, then the `## AI Agent Prompt` heading, then the fenced block.
4. **Position:** always at the very end of the ticket body or report.
5. **Language:** `{{project.artifact_language}}`.

## Ticket version (`sdlc-ticket-create`)

````markdown
---

## AI Agent Prompt

```markdown
### Task: <Title>

### Package Structure
    <path of each folder the work touches, one per line>

### Step-by-Step
1. <step 1>
2. <step 2>

### Constraints
- <project rule that applies, from .agents/sdlc.yaml rules.* or AGENTS.md>
- No unrelated changes

### Expected Outputs
1. `<file>` — <what changes>
```
````

## Review version (`sdlc-pr-review`)

Append whenever the verdict is REQUEST CHANGES **or** APPROVED WITH SUGGESTIONS. With zero findings,
no prompt is needed.

````markdown
---

## AI Agent Prompt

```markdown
# Task: Fix <ID> — <Title>

## Context
<One paragraph: the branch and what the review found.>

## Mission
1. <first objective>

## Step-by-Step
1. <specific file/line edit>
2. Run the verification gate:
    <each command from commands.format_check / lint / typecheck / test, 4-space indented>

## Constraints
- <project rules that apply (invariants, paired files, commit groups)>
- No unrelated changes

## Expected Outputs
1. <path> — <what changes>
```
````
