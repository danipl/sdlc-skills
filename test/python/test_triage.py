"""sdlc-pr-triage scripts: signals, overrides, prerequisites, verdict, verify, plan, and host commands."""
import json
import os
import shutil
import tempfile

from helpers import CONFIG_SCRIPTS, TRIAGE_SCRIPTS, RepoTestCase

import triage_gate
import triage_hosts
import triage_signals

GATE = os.path.join(TRIAGE_SCRIPTS, "triage_gate.py")
SIGNALS = os.path.join(TRIAGE_SCRIPTS, "triage_signals.py")
LINT = os.path.join(CONFIG_SCRIPTS, "output_lint.py")
CATEGORIES = triage_signals.JUDGMENT_CATEGORIES

CONFIG = """\
version: 1
project: {name: demo}
repo: {host: other, integration: direct}
tracker: {type: none}
openspec: {enabled: false}
triage:
  enabled: true
  auto_merge: true
"""


class TriageCase(RepoTestCase):
    """main has a base commit with the config; branch feat is checked out."""

    config_text = CONFIG

    def setUp(self):
        super().setUp()
        self.config(self.config_text)
        self.write("src/app.js", "export const a = 1;\n")
        self.commit("base")
        self.base = self.git("rev-parse", "HEAD").strip()
        self.git("checkout", "-q", "-b", "feat")
        self.out = os.path.realpath(tempfile.mkdtemp(prefix="triage-out-"))
        self.addCleanup(shutil.rmtree, self.out, ignore_errors=True)

    def change(self, rel="src/app.js", text="export const a = 2;\n", message="feat: change"):
        self.write(rel, text)
        self.commit(message)
        self.head = self.git("rev-parse", "HEAD").strip()
        return self.head

    def context(self, **extra):
        ctx = {"schema": "pr-context/v1", "number": 7, "head_sha": self.head, "base_sha": self.base,
               "author": "alex", "from_fork": False, "draft": False, "mergeable": True, "labels": [],
               "unresolved_threads": 0, "approvals": [],
               "checks": [{"name": "build", "required": True, "state": "SUCCESS", "sha": self.head}]}
        ctx.update(extra)
        path = os.path.join(self.out, "ctx.json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(ctx, fh)
        return path

    def review(self, verdict="APPROVED", head=None):
        with open(os.path.join(self.out, "review.json"), "w", encoding="utf-8") as fh:
            json.dump({"schema": "review/v1", "verdict": verdict, "head_sha": head or self.head,
                       "blockers": 0, "round": 1}, fh)

    def judge(self, answers=None):
        answers = answers or {}
        data = {"model": "test", "answers": [dict({"category": c, "answer": "NO", "evidence": "checked"},
                                                  **answers.get(c, {})) for c in CATEGORIES]}
        with open(os.path.join(self.out, "judgment.json"), "w", encoding="utf-8") as fh:
            json.dump(data, fh)

    def gate(self, *args):
        return self.run_script(GATE, *args)

    def triage(self, *sets, mode="ci", judge=True, answers=None, **ctx):
        ctx_path = self.context(**ctx)
        code, out = self.gate("collect", "--pr", "7", "--out", self.out, "--context", ctx_path, "--mode", mode,
                              *[x for s in sets for x in ("--set", s)])
        self.assertEqual(code, 0, out)
        if judge:
            self.judge(answers)
        code, out = self.gate("finalize", "--in", self.out)
        self.assertEqual(code, 0, out)
        return self.result()

    def result(self):
        with open(os.path.join(self.out, "triage.json"), encoding="utf-8") as fh:
            return json.load(fh)

    def rules(self, tri):
        return {(r["category"], r.get("rule")) for r in tri["reasons"]}


class VerdictTest(TriageCase):
    def test_clean_pr_is_auto_merge(self):
        self.change()
        self.review()
        tri = self.triage()
        self.assertEqual(tri["verdict"], "AUTO_MERGE", tri["reasons"])
        self.assertFalse(tri["shadow"])
        with open(os.path.join(self.out, "triage.md"), encoding="utf-8") as fh:
            md = fh.read()
        self.assertIn("# PR Triage:", md)
        self.assertIn("<!-- sdlc:triage:v1 ", md)
        self.assertTrue(md.rstrip().splitlines()[-1].startswith("**Next step:**"))

    def test_no_review_is_blocked(self):
        self.change()
        tri = self.triage()
        self.assertEqual(tri["verdict"], "BLOCKED")
        pre = {p["id"]: p["result"] for p in tri["prerequisites"]}
        self.assertEqual(pre["review_record"], "FAIL")

    def test_review_for_older_commit_is_blocked(self):
        first = self.change()
        self.change(text="export const a = 3;\n")
        self.review(head=first)
        self.assertEqual(self.triage()["verdict"], "BLOCKED")

    def test_review_stays_valid_after_archive_only_commit(self):
        first = self.change()
        self.change("openspec/changes/archive/2026-01-01-x/proposal.md", "done\n", "Archive OpenSpec change")
        self.review(head=first)
        tri = self.triage()
        pre = {p["id"]: p["result"] for p in tri["prerequisites"]}
        self.assertEqual(pre["review_record"], "PASS", tri["prerequisites"])

    def test_red_ci_and_draft_are_blocked(self):
        self.change()
        self.review()
        tri = self.triage(draft=True, checks=[{"name": "build", "state": "FAILURE", "sha": self.head}])
        pre = {p["id"]: p["result"] for p in tri["prerequisites"]}
        self.assertEqual(tri["verdict"], "BLOCKED")
        self.assertEqual((pre["ci_green"], pre["not_draft"]), ("FAIL", "FAIL"))

    def test_ignored_checks_do_not_block(self):
        self.change()
        self.review()
        tri = self.triage(checks=[{"name": "build", "state": "SUCCESS", "sha": self.head},
                                  {"name": "sdlc/triage", "state": "PENDING", "sha": self.head}])
        self.assertEqual(tri["verdict"], "AUTO_MERGE", tri["prerequisites"])

    def test_unknown_facts_are_not_checked_and_need_a_human(self):
        self.change()
        self.review()
        tri = self.triage(mergeable=None, unresolved_threads=None)
        self.assertEqual(tri["verdict"], "HUMAN_REVIEW")
        self.assertIn(("not_checked", "prerequisite:mergeable"), self.rules(tri))

    def test_model_can_only_add_reasons(self):
        self.change()
        self.review()
        tri = self.triage(answers={"architecture": {"answer": "YES", "what": "New cache layer.",
                                                     "check": "Confirm the cache design.", "location": "src/app.js:1"}})
        self.assertEqual(tri["verdict"], "HUMAN_REVIEW")
        self.assertIn(("architecture", "judgment"), self.rules(tri))

    def test_missing_judgment_is_unsure(self):
        self.change()
        self.review()
        tri = self.triage(judge=False)
        self.assertEqual(tri["verdict"], "HUMAN_REVIEW")
        self.assertEqual({j["answer"] for j in tri["judgment"]}, {"UNSURE"})

    def test_fork_needs_a_human(self):
        self.change()
        self.review()
        tri = self.triage(from_fork=True)
        self.assertIn(("provenance", "fork"), self.rules(tri))

    def test_shadow_mode(self):
        self.git("checkout", "-q", "main")
        self.config(CONFIG.replace("auto_merge: true", "auto_merge: false"))
        self.commit("shadow")
        self.base = self.git("rev-parse", "HEAD").strip()
        self.git("checkout", "-q", "-B", "feat")
        self.change()
        self.review()
        tri = self.triage()
        self.assertEqual(tri["verdict"], "AUTO_MERGE")
        self.assertTrue(tri["shadow"])
        code, out = self.gate("plan", "--pr", "7", "--in", self.out, "--context", os.path.join(self.out, "ctx.json"),
                              "--mode", "ci")
        with open(os.path.join(self.out, "actions.json"), encoding="utf-8") as fh:
            plan = json.load(fh)
        self.assertIsNone(plan["merge"])
        self.assertIsNone(plan["status"])

    def test_folder_inside_repository_is_refused(self):
        self.change()
        code, out = self.gate("collect", "--pr", "7", "--out", os.path.join(self.repo, "tmp"), "--context",
                              self.context())
        self.assertEqual(code, 2)
        self.assertIn("inside the repository", out)


class SignalTest(TriageCase):
    def test_hard_signals(self):
        self.write("server/auth/session.py", "x = 1\n")
        self.write(".github/workflows/ci.yml", "on: push\n")
        self.write("db/migrations/001.sql", "DROP TABLE users;\n")
        self.write("AGENTS.md", "rules\n")
        self.write("package.json", '{"dependencies": {"left-pad": "1.0.0"}}\n')
        self.change(message="feat!: new api")
        self.review()
        rules = self.rules(self.triage())
        for expected in [("security", "paths.security"), ("security", "ci_config"),
                         ("breaking_change", "bang_commit"), ("data_loss", "paths.migrations"),
                         ("data_loss", "destructive_sql"), ("rules_change", "rules_file"),
                         ("architecture", "npm_dependency"), ("architecture", "new_top_level")]:
            self.assertIn(expected, rules)

    def test_safe_paths_skip_path_signals_only(self):
        self.git("checkout", "-q", "main")
        self.config(CONFIG + "  paths:\n    safe: ['^docs/']\n")
        self.write("docs/auth/guide.md", "old\n")
        self.commit("safe")
        self.base = self.git("rev-parse", "HEAD").strip()
        self.git("checkout", "-q", "-B", "feat")
        self.change("docs/auth/guide.md", "new\n")
        self.review()
        self.assertEqual(self.triage()["verdict"], "AUTO_MERGE")

    def test_config_is_read_from_the_base_commit(self):
        self.write(".agents/sdlc.yaml", CONFIG + "  max_lines: 100000\n  paths:\n    safe: ['.*']\n")
        self.write("server/auth/x.py", "x = 1\n")
        self.change()
        self.review()
        rules = self.rules(self.triage())
        self.assertIn(("security", "paths.security"), rules)
        self.assertIn(("rules_change", "rules_file"), rules)

    def test_paired_files_reason_only_for_a_touched_section(self):
        self.git("checkout", "-q", "main")
        self.config(CONFIG + "rules:\n  paired_files:\n    - name: Catalog\n      files:\n"
                    "        - {path: README.md, section: '## Skills'}\n        - SKILL.md\n")
        self.write("README.md", "# Demo\n\n## Skills\n\n| a |\n\n## Install\n\nnpm i\n")
        self.write("SKILL.md", "skills\n")
        self.commit("base")
        self.base = self.git("rev-parse", "HEAD").strip()
        self.git("checkout", "-q", "-B", "feat")
        self.change("README.md", "# Demo\n\n## Skills\n\n| a |\n\n## Install\n\nnpx i\n")
        self.review()
        self.assertNotIn(("invariant", "paired_files:Catalog"), self.rules(self.triage()))
        self.change("README.md", "# Demo\n\n## Skills\n\n| a |\n| b |\n\n## Install\n\nnpx i\n")
        self.review()
        self.assertIn(("invariant", "paired_files:Catalog"), self.rules(self.triage()))

    def test_moved_files_into_new_top_level_folder(self):
        self.git("checkout", "-q", "main")
        self.write("src/payments/pay.js", "".join("line %d\n" % i for i in range(20)))
        self.commit("payments")
        self.base = self.git("rev-parse", "HEAD").strip()
        self.git("checkout", "-q", "-B", "feat")
        os.makedirs(os.path.join(self.repo, "billing-service"))
        self.git("mv", "src/payments/pay.js", "billing-service/pay.js")
        self.commit("move")
        self.head = self.git("rev-parse", "HEAD").strip()
        self.review()
        self.assertIn(("architecture", "new_top_level"), self.rules(self.triage()))

    def test_size_limit(self):
        self.change(text="".join("line %d\n" % i for i in range(500)))
        self.review()
        self.assertIn(("size", "size"), self.rules(self.triage()))


class OverrideTest(TriageCase):
    def test_direction(self):
        t = triage_signals.effective_settings({})
        recs = triage_signals.apply_overrides(
            t, ["max_lines=100", "max_lines=5000", "paths.safe+=^docs/", "paths.business_critical+=^src/",
                "allow_suggestions=true", "auto_merge=false", "nonsense=1"], "local")
        self.assertEqual([r["direction"] for r in recs[:6]],
                         ["tighten", "loosen", "loosen", "tighten", "loosen", "tighten"])
        self.assertFalse(recs[6]["applied"])

    def test_loosening_is_refused_in_ci(self):
        t = triage_signals.effective_settings({})
        recs = triage_signals.apply_overrides(t, ["max_lines=5000", "max_lines=10"], "ci")
        self.assertEqual([r["applied"] for r in recs], [False, True])
        self.assertEqual(t["max_lines"], 10)

    def test_base_defaults_cannot_be_removed(self):
        t = triage_signals.effective_settings({})
        default = triage_signals.DEFAULT_PATHS["security"][0]
        rec = triage_signals.apply_overrides(t, ["paths.security-=" + default], "local")[0]
        self.assertFalse(rec["applied"])

    def test_tightening_override_reaches_the_verdict(self):
        self.change()
        self.review()
        tri = self.triage("max_lines=0")
        self.assertIn(("size", "size"), self.rules(tri))


class SignalCommandTest(TriageCase):
    config_text = CONFIG + "  signal_commands:\n    - {name: api, run: tools/api.sh, category: breaking_change, timeout: 5}\n"

    def setUp(self):
        super().setUp()

    def base_script(self, body):
        self.git("checkout", "-q", "main")
        self.write("tools/api.sh", "#!/bin/sh\n" + body)
        os.chmod(os.path.join(self.repo, "tools/api.sh"), 0o755)
        self.commit("script")
        self.base = self.git("rev-parse", "HEAD").strip()
        self.git("checkout", "-q", "-B", "feat")

    def test_signal_from_command(self):
        self.base_script('echo \'{"category":"breaking_change","location":"src/app.js:1","what":"x","check":"y"}\'\n')
        self.change()
        self.review()
        self.assertIn(("breaking_change", "signal_command:api"), self.rules(self.triage()))

    def test_failing_command_is_a_signal(self):
        for body in ("exit 3\n", "echo not-json\n", 'echo \'{"category":"nope","location":"a","what":"b","check":"c"}\'\n'):
            with self.subTest(body=body):
                self.base_script(body)
                self.change(text="export const a = %d;\n" % len(body))
                self.review()
                tri = self.triage()
                self.assertIn(("breaking_change", "signal_command:api"), self.rules(tri))
                self.assertIn("failed", [r for r in tri["reasons"] if r["rule"] == "signal_command:api"][0]["what"])

    def test_command_gets_no_secrets(self):
        self.base_script('[ -z "$GH_TOKEN" ] || exit 9\n')
        self.change()
        self.review()
        self.env["GH_TOKEN"] = "secret-value"
        self.assertNotIn(("breaking_change", "signal_command:api"), self.rules(self.triage()))


class VerifyAndPlanTest(TriageCase):
    def plan(self, *extra):
        code, out = self.gate("plan", "--pr", "7", "--in", self.out, "--context", os.path.join(self.out, "ctx.json"),
                              "--mode", "ci", *extra)
        self.assertEqual(code, 0, out)
        with open(os.path.join(self.out, "actions.json"), encoding="utf-8") as fh:
            return json.load(fh)

    def test_auto_merge_plan(self):
        self.change()
        self.review()
        self.triage()
        plan = self.plan()
        self.assertTrue(plan["verified"])
        self.assertEqual(plan["merge"]["sha"], self.head)
        self.assertEqual(plan["status"]["state"], "success")

    def test_tampered_triage_is_rejected(self):
        self.write("server/auth/x.py", "x = 1\n")
        self.change()
        self.review()
        tri = self.triage()
        self.assertEqual(tri["verdict"], "HUMAN_REVIEW")
        tri["reasons"] = []
        tri["verdict"] = "AUTO_MERGE"
        with open(os.path.join(self.out, "triage.json"), "w", encoding="utf-8") as fh:
            json.dump(tri, fh)
        code, out = self.gate("verify", "--pr", "7", "--in", self.out, "--context",
                              os.path.join(self.out, "ctx.json"), "--mode", "ci")
        self.assertEqual(code, 1)
        self.assertIn("RESULT REJECTED", out)
        plan = self.plan()
        self.assertEqual((plan["verdict"], plan["verified"], plan["merge"]), ("HUMAN_REVIEW", False, None))

    def test_new_push_after_triage_is_rejected(self):
        self.change()
        self.review()
        self.triage()
        self.change(text="export const a = 9;\n")
        self.context()
        plan = self.plan()
        self.assertFalse(plan["verified"])
        self.assertIsNone(plan["merge"])

    def test_loosening_override_in_file_is_ignored_in_ci(self):
        self.change(text="".join("line %d\n" % i for i in range(500)))
        self.review()
        tri = self.triage("max_lines=100000", mode="local")
        self.assertEqual(tri["verdict"], "AUTO_MERGE")
        plan = self.plan()
        self.assertFalse(plan["verified"])

    def test_missing_triage_file_gives_human_review_plan(self):
        self.change()
        self.context()
        plan = self.plan()
        self.assertEqual(plan["verdict"], "HUMAN_REVIEW")
        self.assertTrue(os.path.isfile(plan["comment_file"]))

    def test_human_approval_turns_status_to_success(self):
        self.write("server/auth/x.py", "x = 1\n")
        self.change()
        self.review()
        self.triage(approvals=["maria"])
        plan = self.plan()
        self.assertEqual(plan["status"]["state"], "success")
        self.assertIsNone(plan["merge"])

    def test_outputs(self):
        self.change()
        self.review()
        self.triage()
        code, out = self.gate("outputs", "--in", self.out)
        self.assertIn("verdict=HUMAN_REVIEW", out)  # not verified yet: AUTO_MERGE is never reported
        self.assertIn("triage_verdict=AUTO_MERGE", out)
        self.assertIn("verified=false", out)
        self.gate("verify", "--pr", "7", "--in", self.out, "--context", os.path.join(self.out, "ctx.json"),
                  "--mode", "ci")
        code, out = self.gate("outputs", "--in", self.out)
        self.assertIn("verdict=AUTO_MERGE", out)
        self.assertIn("verified=true", out)
        self.assertIn("head_sha=%s" % self.head, out)

    def test_outputs_after_rejected_verify(self):
        self.change()
        self.review()
        self.triage()
        self.change(text="export const a = 9;\n")
        self.context()
        self.gate("verify", "--pr", "7", "--in", self.out, "--context", os.path.join(self.out, "ctx.json"),
                  "--mode", "ci")
        code, out = self.gate("outputs", "--in", self.out)
        self.assertIn("verdict=HUMAN_REVIEW", out)

    def test_review_marker_for_head_wins(self):
        old = self.change()
        self.change(text="export const a = 3;\n")
        self.config(CONFIG.replace("{host: other, integration: direct}", "{host: github, slug: acme/demo, integration: pr}")
                    + "  identities: [bot]\n")
        marker = '<!-- sdlc:review:v1 {"verdict":"APPROVED","head_sha":"%s","blockers":0} -->'
        bodies = [("bot", marker % self.head), ("bot", marker % old), ("mallory", marker % self.head)]
        orig = (triage_hosts.comment_bodies, triage_hosts.whoami)
        triage_hosts.comment_bodies = lambda host, slug, pr: bodies
        triage_hosts.whoami = lambda host: None
        try:
            rec = triage_gate.find_review(self.repo, self.out, None, {"head_sha": self.head, "number": 7},
                                          triage_signals.effective_settings({"triage": {"identities": ["bot"]}}))
        finally:
            triage_hosts.comment_bodies, triage_hosts.whoami = orig
        self.assertEqual(rec["head_sha"], self.head)
        self.assertIn("bot", rec["found_in"])


class ReportLintTest(TriageCase):
    """The rendered reports follow the output standard: output_lint.py --kind report passes."""

    def report(self, path=None):
        path = path or os.path.join(self.out, "triage.md")
        code, out = self.run_script(LINT, "--kind", "report", path)
        self.assertEqual(code, 0, out)
        self.assertIn("RESULT PASS", out)
        with open(path, encoding="utf-8") as fh:
            md = fh.read()
        self.assertLess(md.index("## Decisions"), md.index("**Next step:**"))
        return md

    def test_auto_merge_report_passes_the_lint(self):
        self.change()
        self.review()
        self.assertEqual(self.triage()["verdict"], "AUTO_MERGE")
        self.assertIn("| Verdict AUTO_MERGE | Agent | `triage.json` verdict |", self.report())

    def test_human_review_report_lists_answers_and_overrides(self):
        self.change()
        self.review()
        cat = CATEGORIES[0]
        tri = self.triage("max_lines=5000", answers={cat: {"answer": "YES", "what": "Looks risky.",
                                                           "check": "Read it."}})
        self.assertEqual(tri["verdict"], "HUMAN_REVIEW")
        md = self.report()
        self.assertIn("| Verdict HUMAN_REVIEW | Agent |", md)
        self.assertIn("| %s: model answered YES, so a human checks it | Agent |" % cat, md)
        self.assertIn("Override `max_lines` = 5000: refused, ", md)

    def test_blocked_report_passes_the_lint(self):
        self.change()
        self.assertEqual(self.triage()["verdict"], "BLOCKED")
        self.report()

    def test_fallback_report_passes_the_lint(self):
        self.change()
        ctx = self.context()
        code, out = self.gate("plan", "--pr", "7", "--in", self.out, "--context", ctx, "--mode", "ci")
        self.assertEqual(code, 0, out)
        with open(os.path.join(self.out, "actions.json"), encoding="utf-8") as fh:
            plan = json.load(fh)
        self.assertEqual(plan["verdict"], "HUMAN_REVIEW")
        self.report(plan["comment_file"])

    def test_no_rows_writes_not_applicable(self):
        self.assertEqual(triage_gate.decisions_section([]), ["## Decisions", "", "N/A — no decisions"])
        self.assertIn("a \\| b", triage_gate.decisions_section([("a | b", "x")])[-1])


class HostCommandTest(TriageCase):
    PLAN = {"comment_file": "/tmp/t.md", "labels_add": ["triage:auto-merged"], "labels_remove": [],
            "reviewers": [], "status": {"sha": "abc1234", "name": "sdlc/triage", "state": "success",
                                        "description": "ok"},
            "approve": True, "merge": {"sha": "abc1234", "method": "squash", "when_checks_pass": True,
                                       "delete_branch": True}}

    def test_github_merge_is_pinned(self):
        cmds = dict(triage_hosts.action_commands("github", "acme/demo", 7, self.PLAN, {}))
        self.assertIn("--match-head-commit", cmds["merge"])
        self.assertIn("abc1234", cmds["merge"])
        self.assertEqual([s for s, _ in triage_hosts.action_commands("github", "acme/demo", 7, self.PLAN, {})],
                         ["comment", "labels-create", "labels+reviewers", "status", "approve", "merge"])

    def test_gitlab_merge_is_pinned(self):
        cmds = dict(triage_hosts.action_commands("gitlab", "acme/demo", 7, self.PLAN, {}))
        self.assertEqual(cmds["merge"][cmds["merge"].index("--sha") + 1], "abc1234")

    def test_other_host_has_no_adapter(self):
        with self.assertRaises(triage_hosts.HostError):
            triage_hosts.action_commands("other", "acme/demo", 7, self.PLAN, {})

    def test_merge_skipped_after_failed_step(self):
        results = triage_hosts.execute([("comment", ["false"]), ("merge", ["true"])])
        self.assertEqual([r["ok"] for r in results], [False, False])
        self.assertIn("skipped", results[1]["detail"])


class FakeRun:
    """Replaces triage_hosts._run: answers by the first matching argv fragment."""

    def __init__(self, answers):
        self.answers = answers
        self.calls = []

    def __call__(self, argv, timeout=60):
        self.calls.append(argv)
        text = " ".join(argv)
        for fragment, answer in self.answers:
            if fragment in text:
                return answer
        return 1, "", "unexpected call: " + text


class HostFactsTest(TriageCase):
    def run_with(self, answers, fn, *args):
        orig = triage_hosts._run
        triage_hosts._run = FakeRun(answers)
        try:
            return fn(*args)
        finally:
            triage_hosts._run = orig

    GH_VIEW = {"number": 7, "url": "u", "headRefOid": "h" * 40, "baseRefOid": "b" * 40, "headRefName": "feat/x",
               "title": "t", "author": {"login": "alex"}, "isCrossRepository": False, "isDraft": False,
               "mergeable": "MERGEABLE", "labels": [],
               "reviews": [{"author": {"login": "old"}, "state": "APPROVED"},
                           {"author": {"login": "maria"}, "state": "APPROVED", "commit": {"oid": "h" * 40}}]}
    GQL = {"data": {"repository": {"pullRequest": {"reviewThreads": {"totalCount": 0, "nodes": []}}}}}

    def github(self, checks_answers):
        answers = [("pr view", (0, json.dumps(self.GH_VIEW), "")), ("api graphql", (0, json.dumps(self.GQL), ""))]
        return self.run_with(checks_answers + answers, triage_hosts.facts, "github", "acme/demo", 7)

    def test_no_required_checks_falls_back_to_all_checks(self):
        f = self.github([("--required", (1, "", "no required checks reported")),
                         ("pr checks", (1, json.dumps([{"name": "test", "state": "FAILURE", "bucket": "fail"}]), ""))])
        self.assertEqual(f["checks"][0]["state"], "FAILURE")

    def test_unreadable_checks_are_not_a_pass(self):
        f = self.github([("pr checks", (1, "", "HTTP 401"))])
        self.assertIsNone(f["checks"])

    def test_approval_needs_the_head_commit(self):
        f = self.github([("pr checks", (0, "[]", ""))])
        self.assertEqual(f["approvals"], ["maria"])

    def test_gitlab_jobs_and_mergeable(self):
        mr = {"iid": 7, "sha": "h" * 40, "diff_refs": {"base_sha": "b" * 40}, "author": {"username": "alex"},
              "source_project_id": 1, "target_project_id": 1, "detailed_merge_status": "not_approved",
              "labels": [], "blocking_discussions_resolved": True, "head_pipeline": {"id": 99, "status": "running"}}
        jobs = [[{"name": "build", "status": "success"}, {"name": "lint", "status": "failed", "allow_failure": True}],
                [{"name": "triage", "status": "running"}]]
        f = self.run_with([("/pipelines/99/jobs", (0, "".join(json.dumps(p) for p in jobs), "")),
                           ("/approvals", (0, json.dumps({"approved_by": []}), "")),
                           ("merge_requests/7", (0, json.dumps(mr), ""))],
                          triage_hosts.facts, "gitlab", "acme/demo", 7)
        self.assertTrue(f["mergeable"])
        self.assertEqual({c["name"]: c["state"] for c in f["checks"]},
                         {"build": "SUCCESS", "lint": "SKIPPED", "triage": "PENDING"})
        mr.pop("head_pipeline")
        f = self.run_with([("/approvals", (0, json.dumps({"approved_by": []}), "")),
                           ("merge_requests/7", (0, json.dumps(mr), ""))],
                          triage_hosts.facts, "gitlab", "acme/demo", 7)
        self.assertIsNone(f["checks"])

    def test_paginated_comments(self):
        pages = json.dumps([{"user": {"login": "a"}, "body": "1"}]) + json.dumps([{"user": {"login": "b"}, "body": "2"}])
        bodies = self.run_with([("issues/7/comments", (0, pages, "")), ("pulls/7/reviews", (0, "[]", ""))],
                               triage_hosts.comment_bodies, "github", "acme/demo", 7)
        self.assertEqual([a for a, _ in bodies], ["a", "b"])

    def test_label_failure_does_not_stop_the_merge(self):
        results = triage_hosts.execute([("labels-create", ["false"]), ("labels+reviewers", ["false"]),
                                        ("merge", ["true"])])
        self.assertEqual([r["ok"] for r in results], [False, False, True])
