#!/usr/bin/env python3
"""Check that this machine has the tools the sdlc skills need for this project.

Read-only: it installs nothing, logs in nowhere, and never prints a token.

Usage:
  doctor.py [--json] [--os darwin|linux|windows]

What it checks is derived from .agents/sdlc.yaml (or the basics when there is no config):
  core        git, Python 3.9+, a YAML parser
  openspec    Node.js + the openspec CLI          (openspec.enabled)
  code host   gh or glab, installed and logged in (repo.host)
  tracker     the tracker's CLI / token; MCP servers are flagged for the agent to confirm
  release     gh for Release Please, the host CLI for workflow releases
  toolchain   every command in commands.toolchain
  local stack lsof, curl, Docker daemon, .env file  (manual_test)
  pr triage   signal command files, identities; on github / gitlab the merge settings (triage.enabled)

Each line: STATUS  TOOL  DETAIL, then "FIX:" / "LOGIN:" lines with the command for this OS.
STATUS is OK, MISSING, OLD, NOT_LOGGED_IN, NOT_RUNNING, WARN, or AGENT (the agent must confirm, for
example that an MCP server is loaded in its session).
Last line: RESULT READY | RESULT AGENT_CHECK | RESULT INCOMPLETE. Exit 1 only for INCOMPLETE.
"""
import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sdlc_config  # noqa: E402

INSTALL = {
    "git": {"darwin": "xcode-select --install   (or: brew install git)", "linux": "sudo apt install git   (Fedora: sudo dnf install git)", "windows": "winget install Git.Git"},
    "python3": {"darwin": "brew install python", "linux": "sudo apt install python3", "windows": "winget install Python.Python.3.12"},
    "yaml": {"any": "python3 -m pip install --user pyyaml   (or: brew install yq)"},
    "node": {"darwin": "brew install node", "linux": "install Node.js 20.19 or later: https://nodejs.org/en/download", "windows": "winget install OpenJS.NodeJS.LTS"},
    "openspec": {"any": "npm install -g @fission-ai/openspec@latest"},
    "gh": {"darwin": "brew install gh", "linux": "sudo apt install gh   (other systems: https://github.com/cli/cli#installation)", "windows": "winget install GitHub.cli"},
    "glab": {"darwin": "brew install glab", "linux": "https://gitlab.com/gitlab-org/cli#installation", "windows": "winget install glab.glab"},
    "acli": {"darwin": "brew tap atlassian/homebrew-acli && brew install acli", "linux": "https://developer.atlassian.com/cloud/acli/guides/install-linux/", "windows": "https://developer.atlassian.com/cloud/acli/guides/install-acli/"},
    "docker": {"darwin": "brew install --cask docker   (then open Docker Desktop)", "linux": "https://docs.docker.com/engine/install/", "windows": "winget install Docker.DockerDesktop"},
    "curl": {"darwin": "brew install curl", "linux": "sudo apt install curl", "windows": "winget install cURL.cURL"},
    "lsof": {"darwin": "included in macOS", "linux": "sudo apt install lsof", "windows": "not available: use WSL for the manual-test scripts"},
}
LOGIN = {
    "gh": "gh auth login",
    "glab": "glab auth login",
    "acli": "acli jira auth login --web",
}


def os_key(forced):
    if forced:
        return forced
    name = platform.system().lower()
    return "darwin" if name == "darwin" else "windows" if name.startswith("win") else "linux"


def run(cmd, cwd=None, timeout=20):
    try:
        out = subprocess.run(cmd, shell=isinstance(cmd, str), cwd=cwd, capture_output=True, text=True, timeout=timeout)
        return out.returncode, (out.stdout + out.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 127, str(exc)


def first_line(text):
    return (text.splitlines() or [""])[0][:90]


def check_triage(g, root, host, add, run):
    """Read-only triage rows. A setting the token cannot read is WARN 'not checked': the user confirms it."""
    why = "PR triage"
    base = "%s/%s" % (g("repo.remote", "origin"), g("repo.default_branch", "main"))
    for cmd in sdlc_config.as_list(g("triage.signal_commands")):
        path = cmd.get("run") if isinstance(cmd, dict) else None
        if path:
            rc, _ = run(["git", "cat-file", "-e", "%s:%s" % (base, path)], cwd=root)
            add("OK" if rc == 0 else "WARN", "triage-signal", "%s %s on %s" % (path, "exists" if rc == 0 else "is missing", base),
                why, None if rc == 0 else "commit the script, or remove it from triage.signal_commands (a missing script sends every PR to a human)")
    if not sdlc_config.as_list(g("triage.identities")):
        add("WARN", "triage-identity", "triage.identities is empty", why,
            "create a triage identity on the host and add its account name (see the triage CI guide, section 7)")
    auto = g("triage.auto_merge") is True
    status_name = g("triage.status_name", "sdlc/triage")
    slug = g("repo.slug")
    if host == "github" and slug and shutil.which("gh"):
        rc, out = run(["gh", "api", "repos/%s" % slug, "--jq", ".allow_auto_merge"])
        add("OK" if rc == 0 and out.strip() == "true" else "WARN", "triage-automerge",
            "allow auto-merge: %s" % (out.strip() if rc == 0 else "not checked"), why,
            None if rc == 0 and out.strip() == "true" else "turn on 'Allow auto-merge' in the repository settings (or set triage.merge_when_checks_pass: false)")
        rc, out = run(["gh", "api", "repos/%s/rules/branches/%s" % (slug, g("repo.default_branch", "main"))])
        if rc != 0:
            add("WARN", "triage-status", "required status %s: not checked (%s)" % (status_name, first_line(out)), why,
                "confirm in the merge rules of the default branch that %s is required" % status_name)
        else:
            required = status_name in out
            add("OK" if required or not auto else "WARN", "triage-status",
                "required status %s: %s" % (status_name, "set" if required else "not set" + ("" if auto else " (not needed in shadow mode)")),
                why, None if required or not auto else "require the status %s in a ruleset or branch protection" % status_name)
    elif host == "gitlab" and slug and shutil.which("glab"):
        from urllib.parse import quote
        rc, out = run(["glab", "api", "projects/%s" % quote(slug, safe="")])
        try:
            data = json.loads(out) if rc == 0 else None
        except ValueError:
            data = None
        if data is None:
            add("WARN", "triage-merge", "project merge settings: not checked", why,
                "confirm 'Pipelines must succeed' in the project's merge request settings")
        else:
            ok = bool(data.get("only_allow_merge_if_pipeline_succeeds"))
            add("OK" if ok or not auto else "WARN", "triage-merge", "pipelines must succeed: %s" % ok, why,
                None if ok or not auto else "turn on 'Pipelines must succeed' in the merge request settings")
    else:
        add("WARN", "triage-host", "repo.host %s: host settings not checked" % host, why,
            "confirm the host checklist of the triage CI guide (section 7) by hand")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--os", choices=["darwin", "linux", "windows"])
    args = ap.parse_args()
    osk = os_key(args.os)
    root = sdlc_config.repo_root()
    path = sdlc_config.find(root)
    cfg = {}
    rows = []

    def add(status, tool, detail, why, fix=None, login=None):
        rows.append({"status": status, "tool": tool, "detail": detail, "why": why,
                     "fix": fix, "login": login})

    def install_cmd(tool):
        table = INSTALL.get(tool, {})
        return table.get(osk) or table.get("any")

    def need_cli(tool, why, version="--version", auth=None):
        """Check a CLI: installed, and logged in when auth is given. Returns True when usable."""
        if not shutil.which(tool):
            add("MISSING", tool, "not installed", why, install_cmd(tool), LOGIN.get(tool))
            return False
        rc, out = run([tool, version])
        if auth:
            arc, aout = run(auth if isinstance(auth, list) else auth.split())
            if arc != 0:
                add("NOT_LOGGED_IN", tool, first_line(aout) or "not logged in", why, None, LOGIN.get(tool))
                return False
        add("OK", tool, first_line(out) if rc == 0 else "installed", why)
        return True

    def cli_status(tool):
        """Status of the last row written for a CLI (OK, MISSING, NOT_LOGGED_IN, ...)."""
        for r in reversed(rows):
            if r["tool"] == tool:
                return r["status"]
        return None

    seen = {}

    def once(key):
        """True the first time a CLI is checked; later callers reuse seen[key] (its last status)."""
        if key in seen:
            return False
        seen[key] = None
        return True

    # --- core -------------------------------------------------------------
    need_cli("git", "every skill")
    if sys.version_info < (3, 9):
        add("OLD", "python3", platform.python_version() + " (need 3.9+)", "helper scripts", install_cmd("python3"))
    else:
        add("OK", "python3", platform.python_version(), "helper scripts")
    parser = None
    try:
        import yaml  # type: ignore  # noqa: F401
        parser = "PyYAML"
    except ImportError:
        parser = "ruby" if shutil.which("ruby") else "yq" if shutil.which("yq") else None
    add("OK" if parser else "MISSING", "yaml-parser", parser or "none of PyYAML, ruby, yq",
        "scripts read .agents/sdlc.yaml", None if parser else install_cmd("yaml"))

    if path:
        try:
            cfg = sdlc_config.load(root)
            add("OK", "sdlc.yaml", os.path.relpath(path, root), "project settings")
        except Exception as exc:  # noqa: BLE001
            add("MISSING", "sdlc.yaml", "cannot parse: %s" % first_line(str(exc)), "project settings",
                "fix the YAML, then: python3 -I <config>/scripts/sdlc_config.py check")
    else:
        add("MISSING", "sdlc.yaml", "no .agents/sdlc.yaml", "project settings", 'say "set up sdlc for this project"')

    g = lambda key, default=None: sdlc_config.get(cfg, key, default)  # noqa: E731

    # --- AGENTS.md --------------------------------------------------------
    if os.path.isfile(os.path.join(root, "AGENTS.md")):
        add("OK", "AGENTS.md", "found", "project rules")
    else:
        add("WARN", "AGENTS.md", "missing", "project rules", 'sdlc-config proposes one (setup step "Agent files")')

    # --- OpenSpec -----------------------------------------------------------
    if g("openspec.enabled", True):
        if not shutil.which("node"):
            add("MISSING", "node", "not installed", "needed by the openspec CLI", install_cmd("node"))
        else:
            rc, out = run(["node", "--version"])
            m = re.match(r"v(\d+)\.(\d+)", out)
            if m and (int(m.group(1)), int(m.group(2))) < (20, 19):
                add("OLD", "node", out + " (need 20.19+)", "needed by the openspec CLI", install_cmd("node"))
            else:
                add("OK", "node", out, "needed by the openspec CLI")
        if need_cli("openspec", "plans, specs, archives"):
            rc, out = run(["openspec", "context", "--json"], cwd=root)
            if rc != 0 or '"root"' not in out:
                add("WARN", "openspec-root", "no OpenSpec root in this repository", "plans and specs",
                    "run `openspec init` yourself when you want specs (the skills never run it)")

    # --- code host ----------------------------------------------------------
    host = g("repo.host", "github")
    host_cli = {"github": "gh", "gitlab": "glab"}.get(host)
    if host_cli and once(host_cli):
        need_cli(host_cli, "pull requests, CI, releases on %s" % host, auth=[host_cli, "auth", "status"])
    elif host == "other":
        add("OK", "code-host", "other: only direct integration and tag releases", "landing")

    # --- tracker ------------------------------------------------------------
    ttype = g("tracker.type", "none")
    tcfg = g("tracker.%s" % ttype, {}) or {}
    if ttype in ("github", "gitlab"):
        cli = "gh" if ttype == "github" else "glab"
        label = "GitHub" if ttype == "github" else "GitLab"
        if once(cli):
            need_cli(cli, "tickets in %s Issues" % label, auth=[cli, "auth", "status"])
        else:
            status = cli_status(cli) or "OK"
            add(status, "tracker", "%s Issues via %s (%s above)" % (label, cli, status), "tickets",
                None if status == "OK" else "fix the %s row above" % cli)
    elif ttype in ("jira", "linear", "youtrack"):
        routes = []
        mcp = tcfg.get("mcp_server") or {"jira": "atlassian", "linear": "linear", "youtrack": "youtrack"}[ttype]
        if ttype == "jira" and shutil.which("acli"):
            rc, out = run(["acli", "jira", "auth", "status"])
            routes.append("acli logged in" if rc == 0 else None)
            if rc != 0:
                add("NOT_LOGGED_IN", "acli", first_line(out) or "not logged in", "Jira through the CLI", None, LOGIN["acli"])
        envs = [tcfg.get(k) for k in ("token_env", "email_env") if tcfg.get(k)]
        default_env = {"jira": ["JIRA_EMAIL", "JIRA_API_TOKEN"], "linear": ["LINEAR_API_KEY"], "youtrack": ["YOUTRACK_TOKEN"]}[ttype]
        envs = envs or default_env
        if all(os.environ.get(e) for e in envs):
            routes.append("token in %s" % ", ".join(envs))
        routes = [r for r in routes if r]
        if routes:
            add("OK", "tracker", "%s: %s" % (ttype, "; ".join(routes)), "tickets")
        else:
            fix = {"jira": "add the Atlassian Rovo MCP server to your agent, or " + install_cmd("acli"),
                   "linear": "add the Linear MCP server (https://mcp.linear.app/mcp) to your agent",
                   "youtrack": "add the YouTrack MCP server to your agent"}[ttype]
            add("AGENT", "tracker", "%s: no CLI or token here; confirm the MCP server `%s` is loaded in the agent" % (ttype, mcp),
                "tickets", fix + "; or set %s" % " and ".join(envs))
    elif ttype == "custom":
        add("AGENT", "tracker", "custom: confirm the agent can reach it (%s)" % ((tcfg.get("access") or "access not set")[:60]),
            "tickets", "run the `read` operation from tracker.custom once")
    else:
        add("OK", "tracker", "none (free-text tickets)", "tickets")

    # --- release ------------------------------------------------------------
    if g("release.enabled", True):
        mode = g("release.mode", "auto")
        if mode in ("release_please", "auto") and host == "github" and once("gh"):
            need_cli("gh", "Release Please", auth=["gh", "auth", "status"])

    # --- project toolchain --------------------------------------------------
    tool_cmds = sdlc_config.as_list(g("commands.toolchain"))
    for cmd in tool_cmds:
        rc, out = run(cmd, cwd=root)
        add("OK" if rc == 0 else "MISSING", "toolchain", "%s → %s" % (cmd, first_line(out) or "exit %d" % rc),
            "build, lint, test commands", None if rc == 0 else "install the tool behind: %s" % cmd)
    if path and not tool_cmds and any(g("commands.%s" % k) for k in ("lint", "test", "typecheck", "format_check")):
        add("WARN", "toolchain", "commands.toolchain is empty", "build, lint, test commands",
            'add the version commands of your build tools, e.g. ["node --version"]')

    # --- local stack --------------------------------------------------------
    mt = g("manual_test", {}) or {}
    if mt.get("services") or mt.get("start"):
        for tool in ("curl", "lsof"):
            if not shutil.which(tool):
                add("MISSING", tool, "not installed", "manual-test scripts", install_cmd(tool))
        text = json.dumps(mt)
        if "docker" in text:
            if not shutil.which("docker"):
                add("MISSING", "docker", "not installed", "local stack", install_cmd("docker"))
            else:
                rc, out = run(["docker", "info", "--format", "{{.ServerVersion}}"])
                add("OK" if rc == 0 else "NOT_RUNNING", "docker", out if rc == 0 else "daemon not running",
                    "local stack", None if rc == 0 else "start Docker Desktop (or: sudo systemctl start docker)")
        env_file = os.path.join(root, mt.get("env_file") or ".env")
        env_example = os.path.join(root, mt.get("env_example") or ".env.example")
        if os.path.isfile(env_example) and not os.path.isfile(env_file):
            add("WARN", ".env", "missing (an example exists)", "local stack",
                "cp %s %s   then fill in the secrets yourself" % (os.path.relpath(env_example, root), os.path.relpath(env_file, root)))

    # --- PR triage ----------------------------------------------------------
    if g("triage.enabled") is True:
        check_triage(g, root, host, add, run)

    bad = [r for r in rows if r["status"] in ("MISSING", "OLD", "NOT_LOGGED_IN", "NOT_RUNNING")]
    agent = [r for r in rows if r["status"] == "AGENT"]
    result = "INCOMPLETE" if bad else "AGENT_CHECK" if agent else "READY"

    if args.json:
        print(json.dumps({"os": osk, "result": result, "checks": rows}, indent=2))
    else:
        for r in rows:
            print("%-13s %-13s %s" % (r["status"], r["tool"], r["detail"]))
            if r["fix"] and r["status"] != "OK":
                print("              FIX:   %s" % r["fix"])
            if r["login"] and r["status"] in ("MISSING", "NOT_LOGGED_IN"):
                print("              LOGIN: %s" % r["login"])
        print("RESULT " + result)
    return 1 if result == "INCOMPLETE" else 0


if __name__ == "__main__":
    sys.exit(main())
