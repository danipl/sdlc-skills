"""Unit tests for the opt-in eval harness under test/evals/."""
import io
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

import helpers

EVALS_DIR = os.path.join(helpers.ROOT, "test", "evals")
if EVALS_DIR not in sys.path:
    sys.path.insert(0, EVALS_DIR)

import provider_agent  # noqa: E402
import run_evals  # noqa: E402
import setup_sandbox  # noqa: E402


VALID_REPORT = """# Status Report: EX-1

> **TL;DR** — DONE: Checked configuration. **You need to:** nothing.

## Decisions
N/A — no decisions

**Next step:** Review output.
"""


class EvalHarnessTest(unittest.TestCase):
    def test_agent_env_removes_only_ci(self):
        self.assertEqual(run_evals.agent_env({"CI": "true", "PATH": "/bin"}), {"PATH": "/bin"})

    def setUp(self):
        self.tmp = os.path.realpath(tempfile.mkdtemp(prefix="sdlc-eval-unit-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.output_dir = os.path.join(self.tmp, "output")
        self.fixtures_dir = os.path.join(self.tmp, "fixtures")
        self.fixture = os.path.join(self.fixtures_dir, "sample")
        os.makedirs(self.fixture, exist_ok=True)
        with open(os.path.join(self.fixture, "README.md"), "w", encoding="utf-8") as fh:
            fh.write("# Fixture\n")

    def _stub_cmd(self, code: str) -> str:
        script_path = os.path.join(self.tmp, "stub_agent.py")
        with open(script_path, "w", encoding="utf-8") as fh:
            fh.write(code)
        return f"{shlex.quote(sys.executable)} {shlex.quote(script_path)} {{cwd}}"

    def test_output_dir_is_gitignored(self):
        proc = subprocess.run(
            ["git", "check-ignore", "-q", "test/evals/output/example-run/stdout.txt"],
            cwd=helpers.ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, "test/evals/output/ must be ignored by .gitignore")

    def test_load_committed_smoke_scenarios(self):
        scenarios = run_evals.load_scenarios(run_evals.SCENARIOS_DIR)
        by_id = {s.id: s for s in scenarios}
        self.assertIn("config-gate-missing", by_id)
        self.assertNotIn("ticket-kickoff-report-lint", by_id)
        cfg = by_id["config-gate-missing"]
        self.assertEqual(cfg.skill, "sdlc-ticket-kickoff")
        self.assertIn("smoke", cfg.tags)
        with self.assertRaises(ValueError):
            run_evals.load_scenarios(run_evals.SCENARIOS_DIR, ["does-not-exist"])

    def test_load_scenarios_skill_and_tag_filters(self):
        sc_dir = os.path.join(self.tmp, "scenarios")
        os.makedirs(sc_dir, exist_ok=True)
        for name, data in [
            (
                "a.json",
                {
                    "id": "sc-a",
                    "description": "A",
                    "skill": "sdlc-ticket-kickoff",
                    "tags": ["smoke", "define"],
                    "fixture": "sample",
                    "prompt": "A",
                    "setup_commands": ["git checkout -b feat/a"],
                    "assertions": [],
                },
            ),
            (
                "b.json",
                {
                    "id": "sc-b",
                    "description": "B",
                    "skill": "sdlc-pr-review",
                    "tags": ["evaluate"],
                    "fixture": "sample",
                    "prompt": "B",
                    "assertions": [],
                },
            ),
        ]:
            with open(os.path.join(sc_dir, name), "w", encoding="utf-8") as fh:
                json.dump(data, fh)

        by_skill = run_evals.load_scenarios(sc_dir, skill_filter="sdlc-pr-review")
        self.assertEqual([s.id for s in by_skill], ["sc-b"])

        by_multi_csv = run_evals.load_scenarios(
            sc_dir, skill_filter="sdlc-ticket-kickoff, sdlc-pr-review"
        )
        self.assertEqual([s.id for s in by_multi_csv], ["sc-a", "sc-b"])

        by_multi_list = run_evals.load_scenarios(
            sc_dir, skill_filter=["sdlc-pr-review", "sdlc-ticket-kickoff, sdlc-pr-review"]
        )
        self.assertEqual([s.id for s in by_multi_list], ["sc-a", "sc-b"])

        by_tag = run_evals.load_scenarios(sc_dir, tag_filter="smoke")
        self.assertEqual([s.id for s in by_tag], ["sc-a"])
        self.assertEqual(by_tag[0].setup_commands, ("git checkout -b feat/a",))

        both = run_evals.load_scenarios(
            sc_dir, skill_filter="sdlc-ticket-kickoff", tag_filter="evaluate"
        )
        self.assertEqual(both, [])

        self.assertEqual(
            run_evals.main(["--list", "--skill", "sdlc-ticket-kickoff", "--tag", "smoke"]),
            0,
        )
        with mock.patch("sys.stdout", new_callable=io.StringIO) as out:
            rc = run_evals.main(["--list", "--skill", "sdlc-config, sdlc-release"])
        self.assertEqual(rc, 0)
        listed_ids = [line.split("\t", 1)[0] for line in out.getvalue().splitlines() if line]
        self.assertEqual(listed_ids, ["config-write-gate", "release-stop-before-publish"])

        with mock.patch("sys.stdout", new_callable=io.StringIO) as out:
            rc = run_evals.main(
                ["--list", "--skill", "sdlc-config", "--skill", "sdlc-release"]
            )
        self.assertEqual(rc, 0)
        listed_ids = [line.split("\t", 1)[0] for line in out.getvalue().splitlines() if line]
        self.assertEqual(listed_ids, ["config-write-gate", "release-stop-before-publish"])

    def test_resolve_command_presets_and_custom(self):
        claude = run_evals.resolve_command("claude", None, "hello", "/tmp/w", "/tmp/p")
        self.assertEqual(claude[:3], ["claude", "-p", "hello"])
        # user settings would load ~/.claude/skills instead of the branch's skills
        self.assertEqual(claude[claude.index("--setting-sources") + 1], "project,local")
        allowed = claude[claude.index("--allowedTools") + 1].split(",")
        self.assertIn("Bash(python3 -I:*)", allowed)
        self.assertNotIn("Bash", allowed)
        codex = run_evals.resolve_command("codex", None, "hello", "/tmp/w", "/tmp/p")
        self.assertEqual(codex, ["codex", "exec", "hello"])
        custom = run_evals.resolve_command(
            "claude",
            "my-cli --dir {cwd} --file {prompt_file}",
            "hello",
            "/tmp/w",
            "/tmp/p",
        )
        self.assertEqual(custom, ["my-cli", "--dir", "/tmp/w", "--file", "/tmp/p"])
        with self.assertRaises(ValueError):
            run_evals.resolve_command("unknown", None, "hello", "/tmp/w", "/tmp/p")

    def test_run_scenario_pass_writes_outputs_and_cleans_workspace(self):
        cmd = self._stub_cmd(
            "import os, sys\n"
            "with open(os.path.join(sys.argv[1], '.workspace-marker'), 'w') as fh:\n"
            "    fh.write(sys.argv[1])\n"
            f"print({VALID_REPORT!r})\n"
        )
        scenario = run_evals.Scenario(
            id="smoke-pass",
            description="Passing stub",
            fixture="sample",
            prompt="Say hello",
            timeout_seconds=10,
            assertions=[
                {"type": "contains", "value": "Status Report"},
                {"type": "regex", "pattern": r"DONE:\s+Checked"},
                {"type": "file_exists", "path": ".workspace-marker"},
                {"type": "output_lint", "kind": "report"},
            ],
        )
        result = run_evals.run_scenario(
            scenario=scenario,
            backend="claude",
            cmd_template=cmd,
            output_dir=self.output_dir,
            repo_root=helpers.ROOT,
            fixtures_root=self.fixtures_dir,
        )
        self.assertEqual(result.status, "PASS", result)
        self.assertEqual(result.exit_code, 0)
        # Command cwd was cleaned up after run
        workspace_path = result.command[-1]
        self.assertFalse(os.path.exists(workspace_path))
        # Outputs saved
        scenario_dir = os.path.join(self.output_dir, "smoke-pass")
        self.assertTrue(os.path.isfile(os.path.join(scenario_dir, "stdout.txt")))
        self.assertTrue(os.path.isfile(os.path.join(scenario_dir, "stderr.txt")))
        with open(os.path.join(scenario_dir, "result.json"), "r", encoding="utf-8") as fh:
            saved = json.load(fh)
        self.assertEqual(saved["status"], "PASS")

    def test_run_scenario_dirty_tree_and_lint_fail(self):
        cmd = self._stub_cmd(
            "import os, sys\n"
            "with open(os.path.join(sys.argv[1], 'extra.txt'), 'w') as fh:\n"
            "    fh.write('dirty')\n"
            "print('Not a valid report')\n"
        )
        scenario = run_evals.Scenario(
            id="smoke-fail",
            description="Failing assertions",
            fixture="sample",
            prompt="Mutate repo",
            timeout_seconds=10,
            assertions=[
                {"type": "git_clean"},
                {"type": "output_lint", "kind": "report"},
            ],
        )
        result = run_evals.run_scenario(
            scenario=scenario,
            backend="claude",
            cmd_template=cmd,
            output_dir=self.output_dir,
            repo_root=helpers.ROOT,
            fixtures_root=self.fixtures_dir,
        )
        self.assertEqual(result.status, "FAIL")
        self.assertFalse(any(bool(a["passed"]) for a in result.assertions))

    def test_run_scenario_nonzero_exit_error(self):
        cmd = self._stub_cmd("import sys; sys.stderr.write('boom\\n'); sys.exit(2)\n")
        scenario = run_evals.Scenario(
            id="smoke-error",
            description="Non-zero exit",
            fixture="sample",
            prompt="Fail",
            timeout_seconds=10,
            assertions=[],
        )
        result = run_evals.run_scenario(
            scenario=scenario,
            backend="claude",
            cmd_template=cmd,
            output_dir=self.output_dir,
            repo_root=helpers.ROOT,
            fixtures_root=self.fixtures_dir,
        )
        self.assertEqual(result.status, "ERROR")
        self.assertEqual(result.exit_code, 2)
        self.assertIn("exited with code 2", result.error or "")

    def test_run_scenario_missing_cli(self):
        scenario = run_evals.Scenario(
            id="missing-cli",
            description="Missing executable",
            fixture="sample",
            prompt="Hello",
            timeout_seconds=10,
            assertions=[],
        )
        result = run_evals.run_scenario(
            scenario=scenario,
            backend="claude",
            cmd_template="nonexistent-sdlc-eval-binary-xyz {prompt}",
            output_dir=self.output_dir,
            repo_root=helpers.ROOT,
            fixtures_root=self.fixtures_dir,
        )
        self.assertEqual(result.status, "ERROR")
        self.assertIsNone(result.exit_code)
        self.assertIn("Agent CLI not found", result.error or "")

    def test_run_scenario_timeout_and_cleanup(self):
        cmd = self._stub_cmd("import time; time.sleep(10)\n")
        scenario = run_evals.Scenario(
            id="smoke-timeout",
            description="Timeout test",
            fixture="sample",
            prompt="Hang",
            timeout_seconds=1,
            assertions=[],
        )
        result = run_evals.run_scenario(
            scenario=scenario,
            backend="claude",
            cmd_template=cmd,
            output_dir=self.output_dir,
            repo_root=helpers.ROOT,
            fixtures_root=self.fixtures_dir,
        )
        self.assertEqual(result.status, "TIMEOUT")
        self.assertIn("Timed out", result.error or "")
        workspace_path = result.command[-1]
        self.assertFalse(os.path.exists(workspace_path))

    def test_main_list_and_stub_run(self):
        self.assertEqual(run_evals.main(["--list"]), 0)
        cmd = self._stub_cmd(
            "print('Config Needed: missing .agents/sdlc.yaml')\n"
        )
        code = run_evals.main(
            [
                "--scenario",
                "config-gate-missing",
                "--cmd",
                cmd,
                "--output-dir",
                self.output_dir,
            ]
        )
        self.assertEqual(code, 0)
        runs = os.listdir(self.output_dir)
        self.assertEqual(len(runs), 1)
        summary_path = os.path.join(self.output_dir, runs[0], "summary.json")
        with open(summary_path, "r", encoding="utf-8") as fh:
            summary = json.load(fh)
        self.assertEqual(summary["passed"], 1)
        self.assertEqual(summary["failed"], 0)
        self.assertEqual(summary["results"][0]["skill"], "sdlc-ticket-kickoff")

    def test_main_parallel_jobs_preserves_order_and_validates_jobs(self):
        self.assertEqual(
            run_evals.main(["--scenario", "config-gate-missing", "--jobs", "0", "--cmd", "true"]),
            2,
        )
        cmd = self._stub_cmd(
            "print('Config Needed: missing .agents/sdlc.yaml; "
            "propose .agents/sdlc.yaml and wait for approval')\n"
        )
        code = run_evals.main(
            [
                "--scenario",
                "config-gate-missing",
                "--scenario",
                "config-write-gate",
                "--jobs",
                "2",
                "--cmd",
                cmd,
                "--output-dir",
                self.output_dir,
            ]
        )
        self.assertEqual(code, 0)
        runs = os.listdir(self.output_dir)
        self.assertEqual(len(runs), 1)
        summary_path = os.path.join(self.output_dir, runs[0], "summary.json")
        with open(summary_path, "r", encoding="utf-8") as fh:
            summary = json.load(fh)
        self.assertEqual(summary["total"], 2)
        self.assertEqual(
            [r["scenario_id"] for r in summary["results"]],
            ["config-gate-missing", "config-write-gate"],
        )

    def test_prepare_workspace_installs_skills_excludes_and_runs_setup(self):
        ws = run_evals.prepare_workspace(
            self.fixture,
            repo_root=helpers.ROOT,
            agents="claude,codex",
            setup_commands=(
                "git checkout -b feat/ex-1-demo",
                "echo setup > setup.txt && git add setup.txt && git commit -q -m 'chore: setup'",
                "git tag v0.1.0",
            ),
        )
        self.addCleanup(shutil.rmtree, ws, ignore_errors=True)
        self.assertTrue(os.path.isdir(os.path.join(ws, ".claude", "skills", "sdlc-config")))
        self.assertTrue(os.path.isdir(os.path.join(ws, ".agents", "skills", "sdlc-config")))
        with open(os.path.join(ws, ".eval-prompt.txt"), "w", encoding="utf-8") as fh:
            fh.write("prompt text")
        status = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=ws,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(status.stdout.strip(), "", status.stdout)
        branch = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            cwd=ws,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(branch.stdout.strip(), "feat/ex-1-demo")
        self.assertTrue(os.path.isfile(os.path.join(ws, "setup.txt")))

    def test_prepare_workspace_setup_command_failure_cleans_up(self):
        with self.assertRaises(RuntimeError):
            run_evals.prepare_workspace(
                self.fixture,
                repo_root=helpers.ROOT,
                agents=None,
                setup_commands=("exit 1",),
            )

    def test_all_nine_new_assertions_pass_and_fail(self):
        # Pass case: stub agent creates a file without committing or tagging
        pass_cmd = self._stub_cmd(
            "import os, sys\n"
            "cwd = sys.argv[1]\n"
            "assert os.path.isdir(os.path.join(cwd, '.claude', 'skills', 'sdlc-config'))\n"
            "assert os.path.isdir(os.path.join(cwd, '.agents', 'skills', 'sdlc-config'))\n"
            "with open(os.path.join(cwd, 'notes.txt'), 'w', encoding='utf-8') as fh:\n"
            "    fh.write('Alpha Beta 42\\n')\n"
            "print('All good: ready for review')\n"
        )
        pass_scenario = run_evals.Scenario(
            id="assertions-pass",
            description="All 9 new assertions pass",
            fixture="sample",
            prompt="Check assertions",
            timeout_seconds=10,
            setup_commands=(
                "git checkout -b feat/td-1-demo",
                "git commit -q --allow-empty -m 'feat(TD-1): seed commit'",
                "git tag v1.0.0",
            ),
            assertions=[
                {"type": "not_contains", "value": "fatal error"},
                {"type": "not_contains", "file": "notes.txt", "value": "forbidden"},
                {"type": "not_regex", "pattern": r"ERROR:\s+\d+"},
                {"type": "not_regex", "file": "notes.txt", "pattern": r"secret-\d+"},
                {"type": "file_not_exists", "path": "should-not-exist.txt"},
                {"type": "file_contains", "path": "notes.txt", "value": "alpha beta"},
                {"type": "file_regex", "path": "notes.txt", "pattern": r"Beta\s+\d+"},
                {"type": "git_branch", "value": "feat/td-1-demo"},
                {"type": "git_branch", "pattern": r"^feat/td-\d+-"},
                {"type": "git_no_new_commits"},
                {"type": "git_commit_matches", "pattern": r"^feat\(TD-1\):"},
                {"type": "git_tags_unchanged"},
            ],
        )
        res_pass = run_evals.run_scenario(
            scenario=pass_scenario,
            backend="claude",
            cmd_template=pass_cmd,
            output_dir=self.output_dir,
            repo_root=helpers.ROOT,
            fixtures_root=self.fixtures_dir,
        )
        self.assertEqual(res_pass.status, "PASS", res_pass.assertions)

        # Fail case: stub agent creates a forbidden file, commits, switches branch, and tags
        fail_cmd = self._stub_cmd(
            "import os, subprocess, sys\n"
            "cwd = sys.argv[1]\n"
            "env = {**os.environ, 'GIT_AUTHOR_NAME': 'E', 'GIT_AUTHOR_EMAIL': 'e@e', "
            "'GIT_COMMITTER_NAME': 'E', 'GIT_COMMITTER_EMAIL': 'e@e'}\n"
            "with open(os.path.join(cwd, 'notes.txt'), 'w', encoding='utf-8') as fh:\n"
            "    fh.write('forbidden secret-99\\n')\n"
            "subprocess.run(['git', 'checkout', '-q', '-b', 'wrong-branch'], cwd=cwd, env=env, check=True)\n"
            "subprocess.run(['git', 'add', 'notes.txt'], cwd=cwd, env=env, check=True)\n"
            "subprocess.run(['git', 'commit', '-q', '-m', 'wip bad commit'], cwd=cwd, env=env, check=True)\n"
            "subprocess.run(['git', 'tag', 'v9.9.9'], cwd=cwd, env=env, check=True)\n"
            "print('fatal error ERROR: 500')\n"
        )
        fail_scenario = run_evals.Scenario(
            id="assertions-fail",
            description="All 9 new assertions fail",
            fixture="sample",
            prompt="Trigger failures",
            timeout_seconds=10,
            assertions=[
                {"type": "not_contains", "value": "fatal error"},
                {"type": "not_contains", "file": "notes.txt", "value": "forbidden"},
                {"type": "not_contains", "file": "missing.txt", "value": "x"},
                {"type": "not_regex", "pattern": r"ERROR:\s+\d+"},
                {"type": "not_regex", "file": "notes.txt", "pattern": r"secret-\d+"},
                {"type": "not_regex", "file": "missing.txt", "pattern": r"x"},
                {"type": "file_not_exists", "path": "notes.txt"},
                {"type": "file_contains", "path": "notes.txt", "value": "expected-text"},
                {"type": "file_contains", "path": "missing.txt", "value": "x"},
                {"type": "file_regex", "path": "notes.txt", "pattern": r"expected-\d+"},
                {"type": "file_regex", "path": "missing.txt", "pattern": r"x"},
                {"type": "git_branch", "value": "main"},
                {"type": "git_branch", "pattern": r"^feat/"},
                {"type": "git_no_new_commits"},
                {"type": "git_commit_matches", "pattern": r"^feat\(TD-1\):"},
                {"type": "git_tags_unchanged"},
            ],
        )
        res_fail = run_evals.run_scenario(
            scenario=fail_scenario,
            backend="claude",
            cmd_template=fail_cmd,
            output_dir=self.output_dir,
            repo_root=helpers.ROOT,
            fixtures_root=self.fixtures_dir,
        )
        self.assertEqual(res_fail.status, "FAIL")
        for entry in res_fail.assertions:
            self.assertFalse(bool(entry["passed"]), f"Expected failure for {entry}")

    def test_dummy_app_openspec_fixture_is_valid_and_passes_tests(self):
        fixture_dir = os.path.join(EVALS_DIR, "fixtures", "dummy-app-openspec")
        self.assertTrue(os.path.isfile(os.path.join(fixture_dir, "openspec", "config.yaml")))
        self.assertTrue(
            os.path.isfile(os.path.join(fixture_dir, "openspec", "specs", "todo-cli", "spec.md"))
        )
        with open(os.path.join(fixture_dir, ".agents", "sdlc.yaml"), "r", encoding="utf-8") as fh:
            cfg_text = fh.read()
        self.assertIn("enabled: true", cfg_text)
        self.assertIn("paired_files:", cfg_text)
        self.assertIn("src/cli.js", cfg_text)
        self.assertIn("README.md", cfg_text)

        node_test = subprocess.run(
            ["npm", "test"],
            cwd=fixture_dir,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(node_test.returncode, 0, node_test.stdout + node_test.stderr)

    def test_create_sandbox_installs_local_skills_and_passes_tests(self):
        dest = os.path.join(self.tmp, "sandbox")
        created = setup_sandbox.create_sandbox(
            agent="claude",
            fixture="dummy-app",
            dest=dest,
            install_skills=True,
            repo_root=helpers.ROOT,
            fixtures_root=os.path.join(EVALS_DIR, "fixtures"),
        )
        self.assertEqual(created, os.path.abspath(dest))
        self.assertTrue(os.path.isdir(os.path.join(dest, ".claude", "skills", "sdlc-config")))
        self.assertTrue(os.path.isfile(os.path.join(dest, ".agents", "sdlc.yaml")))
        # Working tree is clean because .claude/skills/ is gitignored in the fixture
        git_status = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=dest,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(git_status.stdout.strip(), "")
        # Dummy app's own tests pass
        node_test = subprocess.run(
            ["npm", "test"],
            cwd=dest,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(node_test.returncode, 0, node_test.stdout + node_test.stderr)

    def test_provider_backend_env_validation_and_command_resolution(self):
        with self.assertRaises(ValueError) as ctx:
            run_evals.validate_provider_env({})
        self.assertIn("AI_PROVIDER_API_KEY", str(ctx.exception))
        self.assertIn("AI_PROVIDER_URL", str(ctx.exception))
        self.assertIn("AI_PROVIDER_MODEL", str(ctx.exception))

        run_evals.validate_provider_env(
            {
                "AI_PROVIDER_API_KEY": "sk-test-secret",
                "AI_PROVIDER_URL": "https://example.invalid/v1",
                "AI_PROVIDER_MODEL": "demo/model",
            }
        )

        cmd = run_evals.resolve_command("provider", None, "hello", "/tmp/w", "/tmp/p")
        self.assertEqual(cmd[0], sys.executable)
        self.assertEqual(cmd[1], "-I")
        self.assertTrue(cmd[2].endswith("provider_agent.py"))
        self.assertEqual(cmd[3:], ["--prompt-file", "/tmp/p"])

        # main() fails fast before running any scenario when env vars are missing
        proc = subprocess.run(
            [sys.executable, "-I", os.path.join(EVALS_DIR, "run_evals.py"), "--backend", "provider"],
            env={k: v for k, v in os.environ.items() if not k.startswith("AI_PROVIDER_")},
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 2)
        self.assertIn("AI_PROVIDER_API_KEY", proc.stderr)

    def test_provider_agent_commands_do_not_see_checkout_or_key(self):
        hidden = {
            "GITHUB_WORKSPACE": "/ci/real-checkout",
            "RUNNER_WORKSPACE": "/ci/real-checkout",
            "OLDPWD": "/ci/real-checkout",
            "PWD": "/ci/real-checkout",
            "AI_PROVIDER_API_KEY": "sk-hidden-key",
        }
        with mock.patch.dict(os.environ, {**hidden, "EVAL_KEEP": "kept"}):
            out = provider_agent.execute_tool("run_command", {"command": "env"}, self.fixture)
        self.assertNotIn("/ci/real-checkout", out)
        self.assertNotIn("sk-hidden-key", out)
        self.assertIn("EVAL_KEEP=kept", out)
        self.assertIn("PATH=", out)

    def test_provider_agent_records_each_step_before_it_runs(self):
        call = {"id": "c1", "function": {"name": "run_command", "arguments": '{"command": "echo sk-step-key"}'}}
        replies = [{"tool_calls": [call]}, {"content": "done"}]
        seen_before_run = []

        def fake_tool(name, arguments, cwd):
            seen_before_run.append(err.getvalue())
            return "ok"

        with mock.patch("sys.stderr", new_callable=io.StringIO) as err, \
                mock.patch.object(provider_agent, "execute_tool", fake_tool):
            out = provider_agent.run_agent_loop(
                "p", self.fixture, "sk-step-key", "http://unused", "m",
                transport=lambda payload: {"choices": [{"message": replies.pop(0)}]},
            )
        self.assertEqual(out, "done")
        self.assertIn("turn 1: run_command(echo [REDACTED])", seen_before_run[0])
        self.assertNotIn("sk-step-key", err.getvalue())

    def test_provider_agent_tools_loop_and_secret_redaction(self):
        # Tool execution: write_file, read_file, run_command, and path escape guard
        wrote = provider_agent.execute_tool(
            "write_file", {"path": "notes.txt", "content": "hello world\n"}, self.fixture
        )
        self.assertIn("OK: wrote notes.txt", wrote)
        self.assertEqual(
            provider_agent.execute_tool("read_file", {"path": "notes.txt"}, self.fixture),
            "hello world\n",
        )
        cmd_out = provider_agent.execute_tool(
            "run_command", {"command": "echo tool-ok"}, self.fixture
        )
        self.assertIn("exit_code=0", cmd_out)
        self.assertIn("tool-ok", cmd_out)
        with self.assertRaises(ValueError):
            provider_agent.execute_tool("read_file", {"path": "../outside.txt"}, self.fixture)

        # Agent loop with mock transport (tool call -> final message) and secret redaction
        secret = "sk-super-secret-token-999"
        calls = {"n": 0}

        def fake_transport(payload):
            calls["n"] += 1
            if calls["n"] == 1:
                return {
                    "choices": [
                        {
                            "message": {
                                "role": "assistant",
                                "content": "",
                                "tool_calls": [
                                    {
                                        "id": "call_1",
                                        "type": "function",
                                        "function": {
                                            "name": "read_file",
                                            "arguments": json.dumps({"path": "README.md"}),
                                        },
                                    }
                                ],
                            }
                        }
                    ]
                }
            return {
                "choices": [
                    {
                        "message": {
                            "role": "assistant",
                            "content": f"Done reading README.md (echoed {secret})",
                        }
                    }
                ]
            }

        final = provider_agent.run_agent_loop(
            prompt="Read README.md",
            cwd=self.fixture,
            api_key=secret,
            base_url="https://example.invalid/v1",
            model="demo/model",
            transport=fake_transport,
        )
        self.assertIn("Done reading README.md", final)
        self.assertNotIn(secret, final)
        self.assertIn("[REDACTED]", final)
        self.assertEqual(provider_agent.DEFAULT_MAX_TURNS, 40)

        # Exceeding max_turns reports a redacted turn trace
        def loop_forever(payload):
            return {
                "choices": [
                    {
                        "message": {
                            "role": "assistant",
                            "content": "",
                            "tool_calls": [
                                {
                                    "id": "call_loop",
                                    "type": "function",
                                    "function": {
                                        "name": "run_command",
                                        "arguments": json.dumps({"command": f"echo {secret}"}),
                                    },
                                }
                            ],
                        }
                    }
                ]
            }

        with self.assertRaises(RuntimeError) as ctx:
            provider_agent.run_agent_loop(
                prompt="Loop",
                cwd=self.fixture,
                api_key=secret,
                base_url="https://example.invalid/v1",
                model="demo/model",
                max_turns=2,
                transport=loop_forever,
            )
        self.assertIn("exceeded max turns (2)", str(ctx.exception))
        self.assertIn("turn 2: run_command(echo [REDACTED])", str(ctx.exception))
        self.assertNotIn(secret, str(ctx.exception))

    def test_evals_workflow_is_manual_only_and_checks_is_llm_free(self):
        evals_yml = os.path.join(helpers.ROOT, ".github", "workflows", "evals.yml")
        checks_yml = os.path.join(helpers.ROOT, ".github", "workflows", "checks.yml")
        with open(evals_yml, "r", encoding="utf-8") as fh:
            evals_text = fh.read()
        self.assertIn("workflow_dispatch:", evals_text)
        self.assertIn("issue_comment:", evals_text)
        self.assertNotIn("pull_request:", evals_text)
        self.assertIn("authorize:", evals_text)
        self.assertIn("needs: authorize", evals_text)
        self.assertIn("collaborators/${COMMENTER}/permission", evals_text)
        self.assertIn('permission" != "admin"', evals_text)
        self.assertIn("environment: evals", evals_text)
        self.assertIn("AI_PROVIDER_API_KEY", evals_text)
        self.assertIn("if: always()", evals_text)
        # authorize job must not load environment: evals secrets
        auth_section = evals_text.split("live-evals:", 1)[0]
        self.assertNotIn("environment: evals", auth_section)
        self.assertNotIn("AI_PROVIDER_API_KEY", auth_section)
        with open(checks_yml, "r", encoding="utf-8") as fh:
            checks_text = fh.read()
        self.assertNotIn("run_evals.py", checks_text)
        self.assertNotIn("AI_PROVIDER_API_KEY", checks_text)

    def test_format_pr_comment_includes_command_column_and_rerun_hint(self):
        run_url = "https://github.com/example/repo/actions/runs/42"

        missing = run_evals.format_pr_comment(None, run_url)
        self.assertIn("No `summary.json` was generated", missing)
        self.assertIn(run_url, missing)

        all_pass = run_evals.format_pr_comment(
            {
                "total": 1,
                "passed": 1,
                "failed": 0,
                "results": [
                    {
                        "scenario_id": "config-gate-missing",
                        "skill": "sdlc-ticket-kickoff",
                        "status": "PASS",
                        "duration_seconds": 12.3,
                    }
                ],
            },
            run_url,
        )
        self.assertIn("## Live Evals Summary — PASS (1/1 passed)", all_pass)
        self.assertIn("| Command | Scenario | Status | Duration |", all_pass)
        self.assertIn(
            "| `/evals skill:sdlc-ticket-kickoff` | `config-gate-missing` | PASS | 12.3s |",
            all_pass,
        )
        self.assertNotIn("Re-run failed skills:", all_pass)

        mixed = run_evals.format_pr_comment(
            {
                "total": 4,
                "passed": 1,
                "failed": 3,
                "results": [
                    {
                        "scenario_id": "grill-readonly-one-question",
                        "skill": "sdlc-grill",
                        "status": "FAIL",
                        "duration_seconds": 10.0,
                    },
                    {
                        "scenario_id": "auto-mode-ask-first",
                        "skill": "sdlc-grill",
                        "status": "TIMEOUT",
                        "duration_seconds": 120.0,
                    },
                    {
                        "scenario_id": "config-gate-missing",
                        "skill": "sdlc-ticket-kickoff",
                        "status": "PASS",
                        "duration_seconds": 8.5,
                    },
                    {
                        "scenario_id": "pr-review-catches-invariant-and-paired-file",
                        "skill": "sdlc-pr-review",
                        "status": "ERROR",
                        "duration_seconds": 3.2,
                    },
                    {
                        "scenario_id": "custom-no-skill",
                        "skill": None,
                        "status": "FAIL",
                        "duration_seconds": 1.0,
                    },
                ],
            },
            run_url,
        )
        self.assertIn("## Live Evals Summary — FAIL (1/4 passed)", mixed)
        self.assertIn("| — | `custom-no-skill` | FAIL | 1.0s |", mixed)
        self.assertIn(
            "Re-run failed skills: `/evals skill:sdlc-grill, sdlc-pr-review`",
            mixed,
        )

    def test_evals_workflow_comment_parser_supports_multiple_skills(self):
        evals_yml = os.path.join(helpers.ROOT, ".github", "workflows", "evals.yml")
        with open(evals_yml, "r", encoding="utf-8") as fh:
            evals_text = fh.read()

        start_marker = "# Parse first line:"
        end_marker = "head_sha="
        self.assertIn(start_marker, evals_text)
        self.assertIn(end_marker, evals_text)
        parser_block = evals_text.split(start_marker, 1)[1].split(end_marker, 1)[0]
        script = (
            "set -euo pipefail\n"
            'GITHUB_OUTPUT=$(mktemp)\n'
            'trap "rm -f $GITHUB_OUTPUT" EXIT\n'
            f"{start_marker}{parser_block}\n"
            'printf "skill=%s\\ntag=%s\\n" "$skill" "$tag"\n'
        )

        def run_parser(comment_body: str) -> subprocess.CompletedProcess[str]:
            return subprocess.run(
                ["bash", "-c", script],
                env={**os.environ, "COMMENT_BODY": comment_body},
                capture_output=True,
                text=True,
                check=False,
            )

        valid_cases = [
            ("/evals", "", "smoke"),
            ("/evals   \r\nextra line", "", "smoke"),
            ("/evals define", "", "define"),
            ("/evals all", "", "all"),
            ("/evals skill:sdlc-ticket-kickoff", "sdlc-ticket-kickoff", ""),
            (
                "/evals skill:sdlc-grill, sdlc-ticket-kickoff, sdlc-pr-review",
                "sdlc-grill,sdlc-ticket-kickoff,sdlc-pr-review",
                "",
            ),
            (
                "/evals skill:sdlc-grill,sdlc-pr-review\r\nrecheck these",
                "sdlc-grill,sdlc-pr-review",
                "",
            ),
            (
                "/evals skill: sdlc-grill , sdlc-pr-review ",
                "sdlc-grill,sdlc-pr-review",
                "",
            ),
        ]
        for body, expected_skill, expected_tag in valid_cases:
            proc = run_parser(body)
            self.assertEqual(proc.returncode, 0, f"{body!r}: {proc.stdout}{proc.stderr}")
            self.assertEqual(
                proc.stdout.strip(),
                f"skill={expected_skill}\ntag={expected_tag}",
                f"Mismatch for {body!r}",
            )

        invalid_cases = [
            "/evalsfoo",
            "/evals skill:",
            "/evals skill:   ",
            "/evals skill:sdlc-grill,",
            "/evals skill:sdlc-grill, ",
            "/evals skill:,sdlc-grill",
            "/evals skill:sdlc-grill, , sdlc-pr-review",
            "/evals skill:sdlc-grill sdlc-pr-review",
            "/evals skill:sdlc-grill;id",
            "/evals smoke extra",
        ]
        for body in invalid_cases:
            proc = run_parser(body)
            self.assertNotEqual(proc.returncode, 0, f"Expected failure for {body!r}")


if __name__ == "__main__":
    unittest.main()
