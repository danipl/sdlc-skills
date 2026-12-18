import json
import os

from helpers import CONFIG_SCRIPTS, RepoTestCase

SCRIPT = os.path.join(CONFIG_SCRIPTS, "doctor.py")
STATUSES = {"OK", "MISSING", "OLD", "NOT_LOGGED_IN", "NOT_RUNNING", "WARN", "AGENT"}

# A config that needs only git and Python on this machine.
OFFLINE = """\
version: 1
project: {name: demo}
repo: {host: other, integration: direct}
tracker: {type: none}
openspec: {enabled: false}
release: {enabled: false}
"""


class DoctorTest(RepoTestCase):
    def doctor(self, *args):
        code, out = self.run_script(SCRIPT, "--json", *args)
        data = json.loads(out)
        self.assertEqual(code, 1 if data["result"] == "INCOMPLETE" else 0)
        for row in data["checks"]:
            self.assertIn(row["status"], STATUSES)
        return data

    def rows(self, data, tool):
        return [r for r in data["checks"] if r["tool"] == tool]

    def test_no_config_is_incomplete(self):
        data = self.doctor()
        self.assertEqual(data["result"], "INCOMPLETE")
        self.assertEqual(self.rows(data, "sdlc.yaml")[0]["status"], "MISSING")
        self.assertEqual(self.rows(data, "git")[0]["status"], "OK")
        self.assertEqual(self.rows(data, "yaml-parser")[0]["status"], "OK")

    def test_offline_config_is_ready(self):
        self.config(OFFLINE)
        self.write("AGENTS.md", "rules\n")
        data = self.doctor()
        self.assertEqual(data["result"], "READY", data)
        self.assertEqual(self.rows(data, "code-host")[0]["status"], "OK")

    def test_unparsable_config(self):
        self.config("a: [\n")
        data = self.doctor()
        row = self.rows(data, "sdlc.yaml")[0]
        self.assertEqual(row["status"], "MISSING")
        self.assertIn("cannot parse", row["detail"])

    def test_failing_toolchain_command(self):
        self.config(OFFLINE + "commands:\n  toolchain: ['exit 2']\n")
        data = self.doctor()
        self.assertEqual(data["result"], "INCOMPLETE")
        self.assertEqual(self.rows(data, "toolchain")[0]["status"], "MISSING")

    def test_tracker_without_cli_needs_agent_check(self):
        self.config(OFFLINE.replace("{type: none}", "{type: linear, key_prefix: ENG, linear: {team: ENG}}"))
        self.env.pop("LINEAR_API_KEY", None)
        data = self.doctor()
        self.assertEqual(self.rows(data, "tracker")[0]["status"], "AGENT")

    def test_triage_rows_on_other_host(self):
        self.config(OFFLINE + "triage:\n  enabled: true\n  signal_commands:\n    - {name: api, run: tools/api.sh, category: security}\n")
        data = self.doctor()
        self.assertEqual(self.rows(data, "triage-host")[0]["status"], "WARN")
        self.assertEqual(self.rows(data, "triage-identity")[0]["status"], "WARN")
        self.assertEqual(self.rows(data, "triage-signal")[0]["status"], "WARN")
        self.assertNotEqual(data["result"], "INCOMPLETE")

    def test_text_output_and_os_specific_fix(self):
        self.config(OFFLINE + "manual_test:\n  start: ./up.sh\n  env_example: .env.example\n")
        self.write(".env.example", "A=1\n")
        code, out = self.run_script(SCRIPT, "--os", "windows")
        self.assertIn("WARN          .env", out)
        self.assertIn("FIX:   cp .env.example .env", out)
        self.assertTrue(out.strip().splitlines()[-1].startswith("RESULT "))
