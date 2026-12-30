#!/usr/bin/env python3
"""Read the project's .agents/sdlc.yaml for the sdlc-* skill scripts.

Usage:
  sdlc_config.py path                 print the config file path (exit 1 when none)
  sdlc_config.py check                parse the file, print "OK <path>" (exit 1 on error)
  sdlc_config.py get [dotted.key]     print the value (or the whole file) as JSON; null when missing
  sdlc_config.py ready [--skill NAME] is the config complete enough for this skill? (exit 1 when not)
                                      AUTO_MODE names the saved mode: ask | on (sdlc.yaml) | off (CI)
                                      WARN lines name keys that do not block (for example an ignored key)

Other scripts import it:
  sys.path.insert(0, "<config>/scripts"); import sdlc_config; cfg = sdlc_config.load()

YAML is parsed with PyYAML when installed, otherwise with Ruby's built-in YAML, otherwise with yq.
Standard library only; never writes anything.
"""
import json
import os
import re
import shutil
import subprocess
import sys

CANDIDATES = (".agents/sdlc.yaml", ".sdlc.yaml", ".claude/sdlc.yaml")


def repo_root(start=None):
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"],
            cwd=start or os.getcwd(), capture_output=True, text=True, check=True,
        )
        return out.stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return os.getcwd()


def find(root=None):
    root = root or repo_root()
    for rel in CANDIDATES:
        p = os.path.join(root, rel)
        if os.path.isfile(p):
            return p
    return None


def _parse(path):
    try:
        import yaml  # type: ignore
        with open(path, encoding="utf-8") as fh:
            # dates become strings, as with the Ruby and yq paths
            return json.loads(json.dumps(yaml.safe_load(fh) or {}, default=str))
    except ImportError:
        pass
    if shutil.which("ruby"):
        # safe_load with aliases and dates allowed: plain load_file refuses both on Ruby 3.1+ (Psych 4).
        code = (
            "require 'yaml'; require 'json'; require 'date'; t = File.read(ARGV[0]); "
            "d = begin; YAML.safe_load(t, permitted_classes: [Date, Time, Symbol], aliases: true); "
            "rescue ArgumentError; YAML.safe_load(t, [Date, Time, Symbol], [], true); end; "
            "puts JSON.generate(d || {})"
        )
        out = subprocess.run(["ruby", "-e", code, path], capture_output=True, text=True)
        if out.returncode == 0:
            return json.loads(out.stdout)
        msg = (out.stderr.strip().splitlines() or ["ruby could not parse the YAML file"])[0]
        m = re.search(r"\): (.*?) \(Psych::SyntaxError\)", msg)
        raise ValueError(m.group(1) if m else msg[-200:])
    if shutil.which("yq"):
        out = subprocess.run(["yq", "-o", "json", ".", path], capture_output=True, text=True)
        if out.returncode == 0:
            return json.loads(out.stdout or "{}")
        raise ValueError(out.stderr.strip() or "yq could not parse the YAML file")
    raise RuntimeError("no YAML parser found: install PyYAML (pip install pyyaml), Ruby, or yq")


def load(root=None):
    """Return the config as a dict ({} when there is no file)."""
    path = find(root)
    return _parse(path) if path else {}


def get(cfg, dotted, default=None):
    cur = cfg
    for part in [p for p in (dotted or "").split(".") if p]:
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            return default
    return cur


def as_list(value):
    """Commands may be a string or a list; return a list without empty items."""
    if value is None or value == "":
        return []
    if isinstance(value, str):
        return [value]
    return [v for v in value if v]


SCHEMA_VERSION = 1
ENUMS = {
    "repo.host": ("github", "gitlab", "other"),
    "repo.integration": ("pr", "direct"),
    "repo.epic_delivery": ("single_pr", "stacked_prs"),
    "tracker.type": ("github", "gitlab", "jira", "linear", "youtrack", "custom", "none"),
    "adr.location": ("repo", "tracker", "none"),
    "release.mode": ("tag", "release_please", "auto", "workflow"),
    "ui.navigation": ("urls", "state"),
    "research.mode": ("ask", "always", "never"),
}
# Keys a skill needs on top of the base keys: (key, why).
SKILL_NEEDS = {
    "sdlc-ticket-kickoff": [("commands", "the verification gate (format_check, lint, typecheck, test)")],
    "sdlc-epic-delivery": [("commands", "the verification gate"), ("layers", "wave planning and task order")],
    "sdlc-manual-test": [("manual_test", "how to start the local stack (services or start)")],
    "sdlc-pr-review": [("commands", "the verification gate")],
    "sdlc-pr-feedback": [("commands", "the verification gate")],
    "sdlc-release": [("release", "tag format and release mode")],
    "sdlc-pr-triage": [("triage", "PR triage rules (triage.enabled: true)")],
    "wild-frontend-designer": [("ui", "screens, theme, components (ui.enabled: true)"),
                               ("manual_test", "how to start the local stack")],
}


# Reference needs per skill: controls which shared references Step 0 loads.
SKILL_CONTEXT = {
    "sdlc-config": {"output": True, "tracker": False, "code_host": False, "openspec": False, "integration": False, "autonomy": False},
    "sdlc-grill": {"output": True, "tracker": False, "code_host": False, "openspec": False, "integration": False, "autonomy": False},
    "sdlc-ticket-create": {"output": True, "tracker": True, "code_host": False, "openspec": False, "integration": False, "autonomy": True},
    "sdlc-ticket-research": {"output": True, "tracker": True, "code_host": False, "openspec": True, "integration": False, "autonomy": False},
    "sdlc-ticket-audit": {"output": True, "tracker": True, "code_host": False, "openspec": True, "integration": False, "autonomy": True},
    "sdlc-ticket-kickoff": {"output": True, "tracker": True, "code_host": True, "openspec": True, "integration": True, "autonomy": True},
    "sdlc-epic-delivery": {"output": True, "tracker": True, "code_host": True, "openspec": True, "integration": True, "autonomy": True},
    "wild-frontend-designer": {"output": True, "tracker": True, "code_host": True, "openspec": True, "integration": True, "autonomy": True},
    "sdlc-manual-test": {"output": True, "tracker": True, "code_host": False, "openspec": False, "integration": False, "autonomy": True},
    "sdlc-pr-review": {"output": True, "tracker": True, "code_host": True, "openspec": True, "integration": True, "autonomy": True},
    "sdlc-pr-feedback": {"output": True, "tracker": True, "code_host": True, "openspec": True, "integration": False, "autonomy": True},
    "sdlc-pr-triage": {"output": True, "tracker": False, "code_host": True, "openspec": False, "integration": False, "autonomy": True},
    "sdlc-release": {"output": True, "tracker": True, "code_host": True, "openspec": False, "integration": False, "autonomy": True},
}


def context_manifest(cfg, skill=None):
    """Return ordered <config>/references/<file> paths required for skill and cfg."""
    default = {"output": True, "tracker": True, "code_host": True, "openspec": True, "integration": True, "autonomy": True}
    spec = SKILL_CONTEXT.get(skill or "", default)
    refs = ["<config>/references/principles.md"]
    if spec["output"]:
        refs.append("<config>/references/output-standard.md")
    if spec["tracker"]:
        ttype = get(cfg, "tracker.type")
        if ttype and ttype != "none":
            refs.append("<config>/references/tracker-%s.md" % ttype)
    if spec["code_host"] and get(cfg, "repo.host", "github") != "other":
        refs.append("<config>/references/code-host.md")
    if spec["integration"]:
        mode = get(cfg, "repo.integration", "pr")
        refs.append("<config>/references/integration-%s.md" % ("direct" if mode == "direct" else "pr"))
    if spec["openspec"] and get(cfg, "openspec.enabled") is True:
        refs.append("<config>/references/openspec.md")
    auto_on = get(cfg, "autonomy.auto_mode") is True or bool(get(cfg, "autonomy.gates"))
    if auto_on and (spec["autonomy"] or get(cfg, "autonomy.auto_mode") is True):
        refs.append("<config>/references/autonomy.md")
    return refs


# These skills have no routine gate that auto mode could pass, so they never ask for the mode.
NO_AUTO_MODE_QUESTION = ("sdlc-config", "sdlc-ticket-research")


def auto_mode_line(cfg, skill=None, env=None):
    """Return the AUTO_MODE line for `ready` (Step 0.5), or None when the skill does not ask.

    It reports only the saved setting and the CI variable. The user's own words win over it.
    """
    env = os.environ if env is None else env
    if not skill or skill in NO_AUTO_MODE_QUESTION:
        return None
    if get(cfg, "autonomy.auto_mode") is True:
        return "AUTO_MODE: on (sdlc.yaml)"
    if str(env.get("CI", "")).strip().lower() in ("true", "1"):
        return "AUTO_MODE: off (CI)"
    return "AUTO_MODE: ask (no user signal in this session -> ask Yes / No first, step0.md 0.5)"


def triage_problems(cfg):
    """Shape checks for the optional triage section."""
    if "triage" not in cfg:
        return []
    t = cfg["triage"]
    if not isinstance(t, dict):
        return [("triage", "must be a mapping, e.g. 'triage: { enabled: true }'")]
    out = []
    for key in ("enabled", "auto_merge", "allow_suggestions", "require_up_to_date", "approve", "merge_when_checks_pass"):
        if key in t and not isinstance(t[key], bool):
            out.append(("triage.%s" % key, "must be true or false"))
    for key in ("max_files", "max_lines"):
        if key in t and t[key] is not None and (not isinstance(t[key], int) or isinstance(t[key], bool) or t[key] < 1):
            out.append(("triage.%s" % key, "must be a positive number"))
    paths = t.get("paths", {})
    if not isinstance(paths, dict):
        out.append(("triage.paths", "must be a mapping of category -> list of regexes"))
        paths = {}
    for cat, pats in paths.items():
        for pat in as_list(pats):
            try:
                re.compile(str(pat))
            except re.error as exc:
                out.append(("triage.paths.%s" % cat, "invalid regex %r: %s" % (pat, exc)))
    for i, cmd in enumerate(as_list(t.get("signal_commands"))):
        if not isinstance(cmd, dict) or not cmd.get("run") or not cmd.get("category"):
            out.append(("triage.signal_commands[%d]" % i, "needs run and category"))
    return out


DEFAULT_SQUASH_TITLE = "{cc_type}({ID}){bang}: {title}"


def release_problems(cfg):
    """Release Please reads only Conventional subjects on the default branch, so under
    release.mode release_please the landing commit must be Conventional."""
    if get(cfg, "release.mode") != "release_please":
        return []
    out = []
    pattern = get(cfg, "repo.squash_title_pattern", DEFAULT_SQUASH_TITLE)
    if not str(pattern or "").startswith("{cc_type}"):
        out.append(("repo.squash_title_pattern",
                    "%r must start with '{cc_type}' for release.mode release_please, e.g. %r"
                    % (pattern, DEFAULT_SQUASH_TITLE)))
    method = get(cfg, "repo.merge_method", "squash")
    if get(cfg, "repo.integration", "pr") == "pr" and method != "squash":
        out.append(("repo.merge_method",
                    "%r lands branch commits unchanged; release.mode release_please with integration pr needs 'squash'"
                    % method))
    return out


def warnings(cfg):
    """Return a list of (key, problem) that do not block the skills."""
    out = []
    if get(cfg, "repo.pr_title_pattern") and get(cfg, "repo.merge_method", "squash") == "squash":
        out.append(("repo.pr_title_pattern",
                    "ignored with merge_method squash; the PR title comes from squash_title_pattern"))
    return out


def readiness(cfg, path, skill=None):
    """Return a list of (key, problem) that block the sdlc skills; [] means ready."""
    if not path:
        return [("file", "no .agents/sdlc.yaml in this repository")]
    out = []
    if cfg.get("version", SCHEMA_VERSION) != SCHEMA_VERSION:
        out.append(("version", "schema version %r; these skills read version %d" % (cfg.get("version"), SCHEMA_VERSION)))
    if not get(cfg, "project.name"):
        out.append(("project.name", "missing"))
    for key, allowed in ENUMS.items():
        val = get(cfg, key)
        if val is not None and val not in allowed:
            out.append((key, "%r is not one of %s" % (val, ", ".join(allowed))))
    ttype = get(cfg, "tracker.type")
    if not ttype:
        out.append(("tracker.type", "missing (use 'none' for no tracker)"))
    elif ttype != "none":
        if not get(cfg, "tracker.key_prefix"):
            out.append(("tracker.key_prefix", "missing"))
        needed = {"jira": ["tracker.jira.site", "tracker.jira.project"],
                  "linear": ["tracker.linear.team"],
                  "youtrack": ["tracker.youtrack.base_url", "tracker.youtrack.project"],
                  "custom": ["tracker.custom.operations"]}.get(ttype, [])
        out += [(k, "missing for tracker.type %s" % ttype) for k in needed if not get(cfg, k)]
    if get(cfg, "repo.host", "github") in ("github", "gitlab") and not get(cfg, "repo.slug"):
        out.append(("repo.slug", "missing (owner/name)"))
    if get(cfg, "repo.integration") == "pr" and get(cfg, "repo.host") == "other":
        out.append(("repo.integration", "'pr' needs repo.host github or gitlab"))
    if "research" in cfg and not isinstance(cfg["research"], dict):
        out.append(("research", "must be a mapping, e.g. 'research: { mode: never }'"))
    out += triage_problems(cfg)
    out += release_problems(cfg)
    auto = get(cfg, "autonomy.auto_mode")
    if auto is not None and not isinstance(auto, bool):
        out.append(("autonomy.auto_mode", "must be true or false"))
    for key, why in SKILL_NEEDS.get(skill or "", []):
        val = get(cfg, key)
        if key == "commands" and not any(as_list(get(cfg, "commands.%s" % k)) for k in ("format_check", "lint", "typecheck", "test")):
            out.append(("commands", "no format_check, lint, typecheck, or test command — needed for " + why))
        elif key == "manual_test" and not ((val or {}).get("services") or (val or {}).get("start")):
            out.append(("manual_test", "no services and no start command — needed for " + why))
        elif key == "ui" and not get(cfg, "ui.enabled"):
            out.append(("ui", "ui.enabled is not true — needed for " + why))
        elif key == "release" and get(cfg, "release.enabled") is False:
            out.append(("release.enabled", "false: this project does not release with sdlc-release"))
        elif key == "layers" and not val:
            out.append(("layers", "missing — needed for " + why))
        elif key == "triage":
            if get(cfg, "triage.enabled") is not True:
                out.append(("triage.enabled", "is not true — needed for " + why))
            if get(cfg, "repo.host", "github") in ("github", "gitlab") and get(cfg, "repo.integration", "pr") != "pr":
                out.append(("repo.integration", "triage needs pull requests ('pr') on %s" % get(cfg, "repo.host", "github")))
    return out


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "get"
    path = find()
    if cmd == "path":
        if not path:
            print("no sdlc.yaml found (looked for: %s)" % ", ".join(CANDIDATES), file=sys.stderr)
            return 1
        print(path)
        return 0
    if cmd == "check":
        if not path:
            print("FAIL no sdlc.yaml found")
            return 1
        try:
            _parse(path)
        except Exception as exc:  # noqa: BLE001 - report any parser error
            print("FAIL %s: %s" % (path, exc))
            return 1
        print("OK %s" % path)
        return 0
    if cmd == "ready":
        skill = argv[argv.index("--skill") + 1] if "--skill" in argv and argv.index("--skill") + 1 < len(argv) else None
        try:
            cfg = _parse(path) if path else {}
        except Exception as exc:  # noqa: BLE001
            print("NOT_READY file: cannot parse %s: %s" % (path, exc))
            print("RESULT NOT_READY")
            return 1
        if not isinstance(cfg, dict):
            print("NOT_READY file: the top level of %s must be a mapping (key: value)" % path)
            print("RESULT NOT_READY")
            return 1
        problems = readiness(cfg, path, skill)
        for key, problem in problems:
            print("NOT_READY %s: %s" % (key, problem))
        for key, problem in warnings(cfg):
            print("WARN %s: %s" % (key, problem))
        if not problems:
            print("OK %s%s" % (path, " (for %s)" % skill if skill else ""))
            mode = auto_mode_line(cfg, skill)
            if mode:
                print(mode)
            for ref in context_manifest(cfg, skill):
                print("LOAD: %s" % ref)
        print("RESULT " + ("NOT_READY" if problems else "READY"))
        return 1 if problems else 0
    if cmd == "get":
        cfg = _parse(path) if path else {}
        print(json.dumps(get(cfg, argv[2] if len(argv) > 2 else ""), indent=2, default=str))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
