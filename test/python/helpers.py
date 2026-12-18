"""Shared helpers for the script tests: temporary git repositories and script runners."""
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SKILLS = os.path.join(ROOT, "skills")
CONFIG_SCRIPTS = os.path.join(SKILLS, "sdlc-config", "scripts")
MANUAL_TEST_SCRIPTS = os.path.join(SKILLS, "sdlc-manual-test", "scripts")
REVIEW_SCRIPTS = os.path.join(SKILLS, "sdlc-pr-review", "scripts")
TRIAGE_SCRIPTS = os.path.join(SKILLS, "sdlc-pr-triage", "scripts")

for path in (CONFIG_SCRIPTS, MANUAL_TEST_SCRIPTS, REVIEW_SCRIPTS, TRIAGE_SCRIPTS):
    if path not in sys.path:
        sys.path.insert(0, path)

GIT_ENV = {
    "GIT_AUTHOR_NAME": "Test", "GIT_AUTHOR_EMAIL": "test@example.com",
    "GIT_COMMITTER_NAME": "Test", "GIT_COMMITTER_EMAIL": "test@example.com",
    "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1",
}


def script(*parts):
    return os.path.join(SKILLS, *parts)


class RepoTestCase(unittest.TestCase):
    """Each test gets a fresh git repository on branch main, as the working directory."""

    def setUp(self):
        self.repo = os.path.realpath(tempfile.mkdtemp(prefix="sdlc-skills-test-"))
        self.addCleanup(shutil.rmtree, self.repo, ignore_errors=True)
        self.env = {**os.environ, **GIT_ENV}
        self.git("init", "-q", "-b", "main")

    def git(self, *args):
        out = subprocess.run(["git", *args], cwd=self.repo, env=self.env, capture_output=True, text=True)
        if out.returncode != 0:
            raise AssertionError("git %s failed: %s" % (" ".join(args), out.stderr))
        return out.stdout

    def write(self, rel, text):
        path = os.path.join(self.repo, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(textwrap.dedent(text))
        return path

    def config(self, text):
        return self.write(".agents/sdlc.yaml", text)

    def commit(self, message="change"):
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", message)

    def run_script(self, path, *args, stdin=None):
        """Run a script with the test interpreter, in the repository; return (exit code, stdout)."""
        out = subprocess.run([sys.executable, "-I", path, *args], cwd=self.repo, env=self.env,
                             input=stdin, capture_output=True, text=True, timeout=120)
        return out.returncode, out.stdout + out.stderr
