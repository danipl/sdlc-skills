# Decision Brief — how to ask the user

Used by `sdlc-ticket-kickoff`, `sdlc-grill`, `sdlc-epic-delivery`, and any sdlc skill that needs a
decision from the user. A bare question, or a question whose context the user must rebuild alone,
is a defect.

The user must understand a question without reading the code or remembering the analysis. Give the
context first, then the options, then the question. Use this for every decision: a design choice, a
scope change, an Open Question, or a validation fix that changes behavior.

## Before asking

1. **Check every fact you will state.** Each claim in the brief (what the code enforces, what a spec
   says, what a message carries) is something you read in this session, with a `file:line` or spec
   reference. If you did not check it, check it now or write "not checked". A wrong fact leads to a
   wrong recommendation.
2. **Ask only what the user must decide.** If the code, a spec, `openspec/config.yaml`,
   `.agents/sdlc.yaml`, or the ticket answers it, do not ask: state the answer in the report.
3. **One decision per brief.** Two decisions → two briefs, each with its own recommendation.

## The brief (write it in the chat, before the question)

```markdown
### Decision <n>: <short name, in user words — "Who can change the room settings">

**Why I ask:** <what this decides in the plan — which layers, files, or ticket scope change with the answer.>

**How it works today:** <2–4 short sentences, in user terms first, then the technical reason, with evidence.
Explain every project term the first time: "the lobby (the waiting room before the game starts)".>

**The problem:** <who is affected and what goes wrong for them, with a concrete example and numbers.>

| Option | What the user gets | What it costs | Limits / risks | Easy to change later? |
| :--- | :--- | :--- | :--- | :--- |
| 1. <name> (Recommended) | <visible result> | <layers + files, scope inside or outside the ticket> | <what still breaks> | Yes / No — <why> |
| 2. <name> | ... | ... | ... | ... |

**Recommendation:** <option> — <reason, tied to the problem above, not only to "less work">.
```

Rules for the content:
- **Start from the user's view.** Say what a person using the product (one of `{{project.roles}}`)
  sees or cannot do before naming code. Code names come second, as evidence.
- **Name the cost of every option, including the recommended one.** "No backend change" is a cost
  statement only when you also say what the user loses with it.
- **Scope changes are explicit.** If an option grows the ticket beyond its Scope or DoD, say so and
  say what it adds.
- **Recommend against effort only when the problem is small.** If the cheap option leaves the
  ticket's goal unmet, say that plainly, and do not mark it Recommended.

## The question itself (question tool or chat)

If the harness has a question tool (for example `AskUserQuestion` / `ask_question`), use it **after**
the brief message, never instead of it. The question dialog may cover the chat, so it must also stand
alone, in short form:
- **Question text:** one sentence of context + the question. No unexplained project terms.
- **Each option description:** what the user gets, then what it costs, in 1–2 sentences.
- **The recommended option** comes first and has `(Recommended)` in its label.

Without a question tool, end the brief with the numbered options and the question.
