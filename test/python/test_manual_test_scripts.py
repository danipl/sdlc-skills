import os

from helpers import MANUAL_TEST_SCRIPTS, RepoTestCase

import env_ready

READY = os.path.join(MANUAL_TEST_SCRIPTS, "env_ready.py")
STOP = os.path.join(MANUAL_TEST_SCRIPTS, "stack_stop.py")


def last(out):
    return out.strip().splitlines()[-1]


class HelpersTest(RepoTestCase):
    def test_load_env_file(self):
        path = self.write(".env", """\
            # comment
            A=1
            export B = two
            C="quoted value"
            D='single'
            not a pair
            E=
            """)
        self.assertEqual(env_ready.load_env_file(path),
                         {"A": "1", "B": "two", "C": "quoted value", "D": "single", "E": ""})
        self.assertEqual(env_ready.load_env_file(os.path.join(self.repo, "missing")), {})

    def test_read_pid(self):
        self.assertEqual(env_ready.read_pid(self.write("a.pid", "123\n")), 123)
        self.assertIsNone(env_ready.read_pid(self.write("b.pid", "nope")))
        self.assertIsNone(env_ready.read_pid(os.path.join(self.repo, "c.pid")))

    def test_ours_needs_own_pid(self):
        self.assertFalse(env_ready.ours([os.getpid()], None))

    def test_probe_without_health(self):
        self.assertEqual(env_ready.probe(None), (True, "no health check"))

    def test_probe_unreachable(self):
        self.assertEqual(env_ready.probe({"url": "http://127.0.0.1:9/"}), (False, "no answer"))

    def test_state_dir_is_inside_git_dir(self):
        path = env_ready.state_dir(self.repo)
        self.assertEqual(path, os.path.join(self.repo, ".git", "manual-checks"))
        self.assertTrue(os.path.isdir(path))


class EnvReadyTest(RepoTestCase):
    def stop_leftover(self, pid_file):
        pid = env_ready.read_pid(pid_file)
        if pid and pid > 1:  # never 0: killpg(0) would signal the test runner itself
            env_ready.kill_tree(pid, wait=2)

    def test_no_config(self):
        code, out = self.run_script(READY)
        self.assertEqual(code, 0, out)
        self.assertIn("nothing to start", out)
        self.assertEqual(last(out), "RESULT READY")

    def test_check_simple_form(self):
        self.config("manual_test:\n  start: ./up.sh\n  health: [{url: 'http://127.0.0.1:9/'}]\n")
        code, out = self.run_script(READY, "--check")
        self.assertEqual(code, 0, out)
        self.assertIn("WOULD run: ./up.sh", out)
        self.assertNotIn("ACTION", out)

    def test_check_services_form(self):
        self.config("""\
            manual_test:
              services:
                - {name: api, build: make, start: ./api, install: {when_missing: node_modules, cmd: npm ci}}
            """)
        code, out = self.run_script(READY, "--check")
        self.assertEqual(code, 0, out)
        self.assertIn("WOULD api: npm ci", out)
        self.assertIn("WOULD api: build and (re)start", out)
        self.assertNotIn("ACTION", out)

    def test_failing_toolchain(self):
        self.config("commands:\n  toolchain: ['exit 3']\n")
        code, out = self.run_script(READY)
        self.assertEqual(code, 1)
        self.assertIn("FAILED_STEP=toolchain", out)
        self.assertEqual(last(out), "RESULT FAIL")

    def test_failing_simple_start(self):
        self.config("manual_test:\n  start: 'echo boom; exit 1'\n")
        code, out = self.run_script(READY)
        self.assertEqual(code, 1)
        self.assertIn("FAILED_STEP=stack-start", out)
        self.assertIn("  | boom", out)

    def test_failing_build(self):
        self.config("manual_test:\n  services:\n    - {name: api, build: 'exit 1', start: 'sleep 30'}\n")
        code, out = self.run_script(READY)
        self.assertEqual(code, 1)
        self.assertIn("FAILED_STEP=api-build", out)

    def test_start_then_stop_a_service(self):
        self.config("manual_test:\n  services:\n    - {name: worker, start: 'sleep 60'}\n  tips: [use the admin user]\n")
        code, out = self.run_script(READY, "--ticket", "PROJ-1")
        pid_file = os.path.join(self.repo, ".git", "manual-checks", "worker.pid")
        self.addCleanup(self.stop_leftover, pid_file)
        self.assertEqual(code, 0, out)
        self.assertIn("ACTION start worker", out)
        self.assertIn("CARD ticket=PROJ-1", out)
        self.assertIn("CARD tip=use the admin user", out)
        pid = env_ready.read_pid(pid_file)
        self.assertTrue(env_ready.group_alive(pid))

        code, out = self.run_script(STOP)
        self.assertEqual(code, 0, out)
        self.assertIn("Stopped: worker (PID %d" % pid, out)
        self.assertFalse(os.path.exists(pid_file))
        self.assertFalse(env_ready.group_alive(pid))

    def test_stop_with_nothing_running(self):
        self.config("manual_test:\n  services:\n    - {name: worker, start: 'sleep 60'}\n")
        code, out = self.run_script(STOP)
        self.assertEqual(code, 0)
        self.assertIn("nothing (no service started by this checkout)", out)

    def test_stop_simple_form_runs_stop_command(self):
        self.config("manual_test:\n  start: ./up.sh\n  stop: 'exit 4'\n")
        code, out = self.run_script(STOP)
        self.assertEqual(code, 4)
        self.assertIn("Ran: exit 4 (exit 4)", out)
