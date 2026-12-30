import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

from helpers import ROOT

CHECKER = os.path.join(ROOT, "test", "check_skills.py")


class CheckSkillsTest(unittest.TestCase):
    """Run the checker on a copy of skills/ and README.md with one problem added."""

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="sdlc-skills-check-")
        self.addCleanup(shutil.rmtree, self.root, ignore_errors=True)
        shutil.copytree(os.path.join(ROOT, "skills"), os.path.join(self.root, "skills"),
                        ignore=shutil.ignore_patterns("__pycache__"))
        # README.md and the files it links to
        shutil.copy(os.path.join(ROOT, "README.md"), self.root)
        shutil.copy(os.path.join(ROOT, "LICENSE"), self.root)
        shutil.copy(os.path.join(ROOT, "AGENTS.md"), self.root)
        shutil.copytree(os.path.join(ROOT, ".github"), os.path.join(self.root, ".github"))
        shutil.copytree(os.path.join(ROOT, "docs"), os.path.join(self.root, "docs"))
        evals_src = os.path.join(ROOT, "test", "evals")
        if os.path.isdir(evals_src):
            for sub in ("fixtures", "scenarios"):
                src = os.path.join(evals_src, sub)
                if os.path.isdir(src):
                    shutil.copytree(src, os.path.join(self.root, "test", "evals", sub))

    def path(self, rel):
        return os.path.join(self.root, rel)

    def edit(self, rel, old, new, count=1):
        with open(self.path(rel), encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn(old, text)
        with open(self.path(rel), "w", encoding="utf-8") as fh:
            fh.write(text.replace(old, new, count))

    def check(self):
        env = {k: v for k, v in os.environ.items() if k != "GITHUB_ACTIONS"}
        out = subprocess.run([sys.executable, "-I", CHECKER, self.root], capture_output=True, text=True, env=env)
        return out.returncode, out.stdout + out.stderr

    def assertError(self, pattern):
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertRegex(out, r"ERROR .*" + pattern)

    def test_auto_mode_question_missing(self):
        self.edit("skills/sdlc-config/references/step0.md", "Do we activate auto mode in this session?", "Continue?")
        self.assertError("step0.md.*auto mode rule missing")

    def test_auto_mode_trigger_on_epic(self):
        self.edit("skills/sdlc-epic-delivery/SKILL.md", '  - "whole epic"\n', '  - "whole epic"\n  - "auto-mode"\n')
        self.assertError("'auto-mode' is a mode signal")

    def test_grill_direct_call_accepts_auto_mode(self):
        self.edit("skills/sdlc-grill/SKILL.md", "- **Auto mode:** ", "- **Auto mode:** direct user invocation always asks. ")
        self.assertError("must accept auto mode in a direct call")

    def test_part_line_missing(self):
        self.edit("skills/sdlc-release/SKILL.md", "Part: Evaluate", "Stage: Evaluate")
        self.assertError("sdlc-release/SKILL.md:\\d+: no 'Part: ")

    def test_part_line_bad_part(self):
        self.edit("skills/sdlc-release/SKILL.md", "Part: Evaluate", "Part: Ship")
        self.assertError("sdlc-release/SKILL.md:\\d+: Part line must be")

    def test_vision_link_missing(self):
        self.edit("README.md", "[`docs/VISION.md`](docs/VISION.md)", "`docs/VISION.md`")
        self.assertError("README.md does not link to docs/VISION.md")

    def test_principles_missing(self):
        os.remove(self.path("skills/sdlc-config/references/principles.md"))
        self.assertError("principles.md: file is missing")

    def test_skill_missing_from_diagram(self):
        self.edit("README.md", 'G["Release: sdlc-release"]', 'G["Release"]')
        self.assertError("README.md diagram does not name `sdlc-release`")

    def test_kickoff_decision_guard(self):
        self.edit("skills/sdlc-ticket-kickoff/SKILL.md", "ticket-decisions.md", "decision-rules.md", count=-1)
        self.assertError("kickoff does not link ticket-decisions.md")

    def test_real_repository_passes(self):
        out = subprocess.run([sys.executable, "-I", CHECKER], capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stdout)
        self.assertTrue(out.stdout.strip().endswith("RESULT PASS"))

    def test_copy_passes(self):
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_name_must_match_folder(self):
        self.edit("skills/sdlc-release/SKILL.md", "name: sdlc-release", "name: sdlc-releases")
        self.assertError("does not match the folder")

    def test_description_required(self):
        self.edit("skills/sdlc-release/SKILL.md", 'description: "', 'summary: "')
        self.assertError("'description' is missing")

    def test_description_limit(self):
        self.edit("skills/sdlc-release/SKILL.md", 'description: "', 'description: "%s' % ("x " * 600))
        self.assertError("description has \\d+ characters")

    def test_unknown_key(self):
        self.edit("skills/sdlc-release/SKILL.md", "user-invocable: true", "user-invocable: true\ntrigers: []")
        self.assertError("unknown frontmatter key 'trigers'")

    def test_invalid_yaml(self):
        self.edit("skills/sdlc-release/SKILL.md", "user-invocable: true", "user-invocable: [true")
        self.assertError("not valid YAML")

    def test_user_invocable_must_be_bool(self):
        self.edit("skills/sdlc-release/SKILL.md", "user-invocable: true", 'user-invocable: "yes"')
        self.assertError("must be true or false")

    def test_trigger_shared_by_two_skills(self):
        self.edit("skills/sdlc-release/SKILL.md", '  - "cut a release"', '  - "Grill Me"')
        self.assertError("trigger 'Grill Me' is also a trigger of sdlc-grill")

    def test_skill_too_long(self):
        with open(self.path("skills/sdlc-release/SKILL.md"), "a", encoding="utf-8") as fh:
            fh.write("line\n" * 400)
        self.assertError("SKILL.md has \\d+ lines")

    def test_broken_link(self):
        self.edit("skills/sdlc-release/SKILL.md", "](../sdlc-config/references/step0.md)",
                  "](../sdlc-config/references/step-0.md)")
        self.assertError(re.escape("broken link: ../sdlc-config/references/step-0.md"))

    def test_missing_reference_path(self):
        self.edit("skills/sdlc-config/references/step0.md", "<config>/references/autonomy.md",
                  "<config>/references/autonomie.md")
        self.assertError("path does not exist: <config>/references/autonomie.md")

    def test_unknown_skill_name(self):
        self.edit("skills/sdlc-grill/SKILL.md", "hands off to sdlc-ticket-create", "hands off to sdlc-ticket-make")
        self.assertError("'sdlc-ticket-make' is not a skill")

    def test_unknown_script_name(self):
        self.edit("skills/sdlc-pr-review/SKILL.md", "pr_review_checks.py", "review_checks.py")
        self.assertError("no script named review_checks.py")

    def test_skill_missing_from_readme(self):
        self.edit("README.md", "| `sdlc-release` |", "| release |")
        self.assertError("does not list `sdlc-release`")

    def test_folder_without_skill_md(self):
        os.makedirs(self.path("skills/sdlc-empty"))
        self.assertError("skill folder has no SKILL.md")

    def test_step0_link_missing(self):
        self.edit("skills/sdlc-release/SKILL.md", "step0.md", "setup.md", count=-1)
        self.assertError("does not link step0.md")

    def test_step0_ready_command_missing(self):
        self.edit("skills/sdlc-release/SKILL.md", "sdlc_config.py ready --skill sdlc-release", "sdlc_config.py check")
        self.assertError("does not name 'sdlc_config.py ready --skill sdlc-release'")

    def test_output_standard_missing(self):
        self.edit("skills/sdlc-release/SKILL.md", "output-standard.md", "style.md", count=-1)
        self.assertError("does not reference output-standard.md")

    def test_decisions_section_missing_in_report_template(self):
        self.edit("skills/sdlc-release/SKILL.md", "## Decisions", "## Notes", count=-1)
        self.assertError("without a '## Decisions' section")

    def test_unknown_gate_id_in_part_line(self):
        self.edit("skills/sdlc-release/SKILL.md", "`release.publish`", "`release.magic`")
        self.assertError("unknown gate ID 'release.magic'")

    def test_kickoff_missing_pr_lint_guard(self):
        self.edit("skills/sdlc-ticket-kickoff/SKILL.md", "output_lint.py --kind pr", "output_lint.py --kind report", count=-1)
        self.assertError("sdlc-ticket-kickoff does not reference 'output_lint.py --kind pr'")

    def test_epic_delivery_missing_pr_lint_guard(self):
        self.edit("skills/sdlc-epic-delivery/SKILL.md", "output_lint.py --kind pr", "output_lint.py --kind report", count=-1)
        self.assertError("sdlc-epic-delivery does not reference 'output_lint.py --kind pr'")

    def test_audit_missing_ticket_decisions_guard(self):
        self.edit("skills/sdlc-ticket-audit/SKILL.md", "ticket-decisions.md", "decisions.md", count=-1)
        self.assertError("sdlc-ticket-audit does not reference ticket-decisions.md")

    def test_eval_scenario_invalid_json(self):
        with open(self.path("test/evals/scenarios/broken.json"), "w", encoding="utf-8") as fh:
            fh.write("{not valid json")
        self.assertError("invalid scenario JSON")

    def test_eval_scenario_missing_fixture(self):
        with open(self.path("test/evals/scenarios/bad-fixture.json"), "w", encoding="utf-8") as fh:
            fh.write('{"id": "bad", "fixture": "does-not-exist", "assertions": [{"type": "git_clean"}]}')
        self.assertError("scenario fixture 'does-not-exist' does not exist")

    def test_eval_scenario_empty_assertions(self):
        with open(self.path("test/evals/scenarios/no-asserts.json"), "w", encoding="utf-8") as fh:
            fh.write('{"id": "bad", "fixture": "no-config", "assertions": []}')
        self.assertError("non-empty 'assertions' list")

    def test_eval_scenario_unknown_skill(self):
        with open(self.path("test/evals/scenarios/bad-skill.json"), "w", encoding="utf-8") as fh:
            fh.write('{"id": "bad", "fixture": "no-config", "skill": "sdlc-ghost", "assertions": [{"type": "git_clean"}]}')
        self.assertError("scenario 'skill' 'sdlc-ghost' is not a skill")

    def test_skill_over_200_lines_fails(self):
        with open(self.path("skills/sdlc-manual-test/SKILL.md"), "a", encoding="utf-8") as fh:
            fh.write("extra line\n" * 160)
        self.assertError("sdlc-manual-test/SKILL.md:200: SKILL.md has")

    def test_target_description_warns_over_500_chars(self):
        rel = "skills/sdlc-release/SKILL.md"
        with open(self.path(rel), encoding="utf-8") as fh:
            text = fh.read()
        text = re.sub(r'^description: .*$', 'description: "%s"' % ("word " * 110).strip(), text, count=1, flags=re.M)
        with open(self.path(rel), "w", encoding="utf-8") as fh:
            fh.write(text)
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertIn("WARN skills/sdlc-release/SKILL.md:1: description has", out)
        self.assertIn("target <=500", out)

    def test_prints_size_stats(self):
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertRegex(out, r"Checked \d+ skills \(\d+ lines, \d+ bytes, ~\d+ tokens\)")


if __name__ == "__main__":
    unittest.main()
