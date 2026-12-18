"""sdlc-pr-triage scripts: signals, overrides, prerequisites, verdict, verify, plan, and host commands."""
import json
import os
import shutil
import tempfile

from helpers import TRIAGE_SCRIPTS, RepoTestCase

import triage_hosts
import triage_signals

GATE = os.path.join(TRIAGE_SCRIPTS, "triage_gate.py")
SIGNALS = os.path.join(TRIAGE_SCRIPTS, "triage_signals.py")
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
        self.assertIn("verdict=AUTO_MERGE", out)
        self.assertIn("head_sha=%s" % self.head, out)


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
                         ["comment", "labels+reviewers", "status", "approve", "merge"])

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
