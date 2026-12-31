import os

from helpers import CONFIG_SCRIPTS, SKILLS, RepoTestCase

SCRIPT = os.path.join(CONFIG_SCRIPTS, "output_lint.py")

REPORT = """\
# Review: PROJ-1 Add login

> **TL;DR** — DONE: the login form works. **You need to:** merge the pull request.

The form checks the email and the password.

## Decisions

| Decision | Made by | Where |
| :--- | :--- | :--- |
| Keep the old password rules | You | `design.md` D1 |

**Next step:** merge the pull request.
"""


PR_BODY = """\
## Summary
Adds clear PR body checks for human and AI reviewers.

## Why
Reviewers cannot see what a change does.

## How
- PR bodies summarize the delivery, approach, and design highlights.

## Design analysis
N/A — small documentation and script change.

## Non-functional impact
None

## How to review & test
1. The lint rule in `output_lint.py`.
- CI on the PR.
"""

EXAMPLE = os.path.join(SKILLS, "sdlc-config", "references", "pr-body-example.md")


class OutputLintTest(RepoTestCase):
    def lint(self, text, kind="artifact", *extra):
        code, out = self.run_script(SCRIPT, "--kind", kind, *extra, stdin=text)
        return code, out

    def assertPass(self, text, kind="artifact", *extra):
        code, out = self.lint(text, kind, *extra)
        self.assertEqual(code, 0, out)
        self.assertEqual(out.strip().splitlines()[-1], "RESULT PASS")
        return out

    def assertFail(self, text, expected, kind="artifact", *extra):
        code, out = self.lint(text, kind, *extra)
        self.assertEqual(code, 1, out)
        self.assertEqual(out.strip().splitlines()[-1], "RESULT FAIL")
        self.assertIn(expected, out)
        return out

    def test_plain_text_passes(self):
        self.assertPass("The build ran and 12 tests passed.\n")

    def test_banned_word_and_inflection(self):
        self.assertFail("We leverage the cache.\n", "banned word 'leverage'")
        self.assertFail("We leveraged the cache.\n", "banned word 'leveraged'")

    def test_banned_phrase(self):
        self.assertFail("Let me know if it fails.\n", "banned phrase 'let me know if'")

    def test_code_is_not_linted(self):
        self.assertPass("Run `leverage --robust` now.\n\n```\nleverage robust\n```\n")

    def test_lint_off_region(self):
        self.assertPass("Avoid these words:\n<!-- lint-off -->\nleverage, robust\n<!-- lint-on -->\nDone.\n")

    def test_chatty_opener_and_exclamation(self):
        self.assertFail("Sure, the file is saved.\n", "chatty opener")
        self.assertFail("It works!\n", "exclamation mark")

    def test_emoji_rules(self):
        self.assertFail("Done 🎉\n", "emoji")
        self.assertPass("| Check | Result |\n| :--- | :--- |\n| lint | ✅ |\n")
        out = self.assertPass("Lint ✅\n")
        self.assertIn("WARN 1: result emoji outside a table", out)

    def test_attribution_line_is_allowed(self):
        self.assertPass("Fix the bug.\n\n🤖 Generated with [Claude Code](https://claude.com/claude-code)\n")

    def test_placeholders(self):
        self.assertFail("Ticket <ID> is done.\n", "unfilled placeholder <ID>")
        self.assertFail("Ticket {{tracker.key}} is done.\n", "unfilled placeholder")
        self.assertPass("Ticket <ID> is done.\n", "artifact", "--template")

    def test_warnings_do_not_fail(self):
        out = self.assertPass("It should work in order to pass.\n")
        self.assertIn("unverified claim", out)
        self.assertIn("use 'to'", out)

    def test_report_shape(self):
        self.assertPass(REPORT, "report")
        self.assertFail(REPORT.replace("# Review: PROJ-1", "Review PROJ-1"), "first line must be", "report")
        self.assertFail(REPORT.replace("> **TL;DR**", "TL;DR"), "missing TL;DR line", "report")
        self.assertFail(REPORT.replace("DONE:", "OK:"), "TL;DR must be", "report")
        self.assertFail(REPORT.replace("**Next step:**", "Next:"), "last line must be", "report")
        self.assertFail(REPORT.replace("**Next step:** merge the pull request.", "**Recommendation:** merge it."),
                        "recommendation needs", "report")

    def test_report_omitted_optional_section_passes(self):
        text = REPORT.replace(
            "The form checks the email and the password.",
            "## Analysis\n\nOptional analysis.\n\nThe form checks the email and the password.",
        )
        self.assertPass(text, "report")
        self.assertPass(text.replace("## Analysis\n\nOptional analysis.\n\n", ""), "report")

    def test_report_required_content_still_fails_after_optional_omission(self):
        text = REPORT.replace(
            "The form checks the email and the password.",
            "## Analysis\n\nOptional analysis.\n\nThe form checks the email and the password.",
        ).replace("## Analysis\n\nOptional analysis.\n\n", "")
        for candidate, expected in (
            (text.replace("> **TL;DR**", "TL;DR"), "missing TL;DR line"),
            (text.replace("## Decisions", "## Notes"), "missing '## Decisions' section"),
            (text.replace("**Next step:**", "Next:"), "last line must be"),
        ):
            with self.subTest(expected=expected):
                self.assertFail(candidate, expected, "report")

    def test_commit_message(self):
        self.assertPass("Fix the login redirect\n\nThe form now sends the user home.\n", "commit")
        self.assertFail("x" * 73 + "\n", "max 72", "commit")
        self.assertFail("Fix the login redirect.\n", "ends with a period", "commit")
        self.assertFail("Fix the login redirect\nbody\n", "blank line", "commit")
        out = self.assertPass("fix: Fixed the login redirect\n", "commit")
        self.assertIn("imperative mood", out)

    def test_project_terms_from_config(self):
        self.config("communication:\n  banned_extra: [synergize]\n  allow: [robust]\n")
        self.assertFail("We synergize teams.\n", "banned phrase 'synergize'")
        self.assertPass("The parser is robust.\n")

    def test_reads_a_file(self):
        path = self.write("out.md", "Done 🎉\n")
        code, out = self.run_script(SCRIPT, "--kind", "artifact", path)
        self.assertEqual(code, 1)
        self.assertIn("emoji", out)

    def test_report_without_decisions_fails(self):
        text = REPORT.replace("## Decisions", "## Notes")
        self.assertFail(text, "missing '## Decisions' section", "report")

    def test_report_with_empty_decisions_fails(self):
        start = REPORT.index("## Decisions")
        end = REPORT.index("**Next step:**")
        text = REPORT[:start] + "## Decisions\n\n" + REPORT[end:]
        self.assertFail(text, "needs a table with a 'Made by' column", "report")

    def test_report_with_na_decisions_passes(self):
        start = REPORT.index("## Decisions")
        end = REPORT.index("**Next step:**")
        text = REPORT[:start] + "## Decisions\n\nN/A — no decisions\n\n" + REPORT[end:]
        self.assertPass(text, "report")

    def test_artifact_needs_no_decisions(self):
        self.assertPass("The build ran and 12 tests passed.\n", "artifact")

    def test_pr_body_passes(self):
        self.assertPass(PR_BODY, "pr")

    def test_pr_body_missing_sections(self):
        for name in ("Summary", "Why", "How", "Design analysis", "Non-functional impact", "How to review & test"):
            text = PR_BODY.replace("## %s\n" % name, "## Other\n")
            self.assertFail(text, "missing '%s' section" % name, "pr")

    def test_pr_body_thin_design_analysis_fails(self):
        text = PR_BODY.replace(
            "N/A — small documentation and script change.",
            "Updated the service to handle retries.",
        )
        self.assertFail(text, "'Design analysis' needs structured evidence", "pr")

    def test_pr_body_structured_design_analysis_passes(self):
        for block in (
            "```mermaid\nflowchart LR\n  A --> B\n```",
            "- **Invariants:** preserves tenant isolation.",
            "| Area | Risk |\n| :--- | :--- |\n| API | Low |",
        ):
            with self.subTest(block=block[:20]):
                text = PR_BODY.replace("N/A — small documentation and script change.", block)
                self.assertPass(text, "pr")

    def test_ticket_body_passes_and_rejects_missing_or_empty(self):
        ticket = """\
## Problem
Issues lack technical context.

## Goal
Include requirements and technical context in every ticket.

## Scope
- Update ticket template and linter.

## Out of Scope
- Editing closed issues.

## Functional & Non-Functional Requirements
- Functional: template includes required headings.

## Technical Context
N/A — documentation update only.

## Definition of Done
- Ticket linter passes.
"""
        self.assertPass(ticket, "ticket")
        for name in (
            "Problem",
            "Goal",
            "Scope",
            "Out of Scope",
            "Functional & Non-Functional Requirements",
            "Technical Context",
            "Definition of Done",
        ):
            with self.subTest(missing=name):
                self.assertFail(ticket.replace("## %s\n" % name, "## Other\n"), "missing '%s' section" % name, "ticket")
        empty_ctx = ticket.replace("N/A — documentation update only.\n", "")
        self.assertFail(empty_ctx, "'Technical Context' section is empty", "ticket")

    def test_pr_body_rejects_legacy_what_changes(self):
        legacy = """\
## Why
Reviewers cannot see what a change does.

## What changes
- Legacy section only.

## Non-functional impact
None
"""
        code, out = self.lint(legacy, "pr")
        self.assertEqual(code, 1, out)
        self.assertEqual(out.strip().splitlines()[-1], "RESULT FAIL")
        for name in ("Summary", "How", "Design analysis"):
            self.assertIn("missing '%s' section" % name, out)

    def test_pr_body_empty_section(self):
        text = PR_BODY.replace("Adds clear PR body checks for human and AI reviewers.\n", "")
        self.assertFail(text, "'Summary' section is empty", "pr")

    def test_pr_body_level_three_headings_and_case(self):
        text = (
            PR_BODY.replace("## Summary", "### summary")
            .replace("## Why", "### why")
            .replace("## How\n", "#### how\n")
            .replace("## Design analysis", "### design Analysis")
        )
        self.assertPass(text, "pr")

    def test_pr_body_heading_in_code_block_does_not_count(self):
        text = PR_BODY.replace("## Non-functional impact\nNone\n", "```text\n## Non-functional impact\n```\n")
        self.assertFail(text, "missing 'Non-functional impact' section", "pr")

    def test_pr_body_process_noise_warns_without_failing(self):
        text = PR_BODY + "\nGenerated by sdlc-ticket-kickoff and linked to OpenSpec.\n"
        out = self.assertPass(text, "pr")
        self.assertIn("WARN", out)
        self.assertIn("process noise 'sdlc-ticket-kickoff'", out)
        self.assertIn("process noise 'OpenSpec'", out)

    def test_pr_body_process_noise_ignored_in_code_blocks_and_inline(self):
        text = (
            PR_BODY
            + "\nMentioned as `sdlc-ticket-kickoff` and `OpenSpec`.\n"
            + "\n```text\nsdlc-pr-review and OpenSpec\n```\n"
        )
        out = self.assertPass(text, "pr")
        self.assertNotIn("process noise", out)

    def test_pr_body_process_noise_respects_communication_allow(self):
        self.config("communication:\n  allow: [openspec, 'sdlc-*']\n")
        text = PR_BODY + "\nUpdated sdlc-ticket-kickoff and OpenSpec docs.\n"
        out = self.assertPass(text, "pr")
        self.assertNotIn("process noise", out)

    def test_pr_body_worked_example_passes(self):
        with open(EXAMPLE, encoding="utf-8") as f:
            body = f.read().split("\n---\n", 1)[1]
        out = self.assertPass(body, "pr")
        self.assertNotIn("process noise", out)

    def test_artifact_needs_no_pr_sections(self):
        self.assertPass("The build ran and 12 tests passed.\n", "artifact")

    def test_landing_title_under_release_please(self):
        self.config("version: 1\nrelease: { mode: release_please }\n")
        self.assertFail("[SK-1] Add x\n", "not a Conventional Commit subject", "commit", "--landing")
        for subject in ("feat(SK-1): Add x", "fix(SK-1)!: Drop y", "chore: Bump z"):
            with self.subTest(subject=subject):
                self.assertPass(subject + "\n", "commit", "--landing")

    def test_branch_commit_keeps_its_pattern(self):
        self.config("version: 1\nrelease: { mode: release_please }\n")
        self.assertPass("[SK-1] Add x\n", "commit")

    def test_landing_title_free_without_release_please(self):
        self.config("version: 1\nrelease: { mode: tag }\n")
        self.assertPass("[SK-1] Add x\n", "commit", "--landing")
