"""Unit tests for the opt-in eval harness under test/evals/."""
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

import helpers

EVALS_DIR = os.path.join(helpers.ROOT, "test", "evals")
if EVALS_DIR not in sys.path:
    sys.path.insert(0, EVALS_DIR)

import run_evals  # noqa: E402
import setup_sandbox  # noqa: E402


VALID_REPORT = """# Status Report: EX-1

> **TL;DR** — DONE: Checked configuration. **You need to:** nothing.

## Decisions
N/A — no decisions

**Next step:** Review output.
"""


class EvalHarnessTest(unittest.TestCase):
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
        ids = {s.id for s in scenarios}
        self.assertIn("config-gate-missing", ids)
        self.assertIn("ticket-kickoff-report-lint", ids)
        with self.assertRaises(ValueError):
            run_evals.load_scenarios(run_evals.SCENARIOS_DIR, ["does-not-exist"])

    def test_resolve_command_presets_and_custom(self):
        claude = run_evals.resolve_command("claude", None, "hello", "/tmp/w", "/tmp/p")
        self.assertEqual(claude, ["claude", "-p", "hello"])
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


if __name__ == "__main__":
    unittest.main()
