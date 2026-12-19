#!/usr/bin/env python3
"""Layer 2 of sdlc-pr-triage: hard signals from the diff. No model, no network.

Usage:
  triage_signals.py --base SHA --head SHA [--branch NAME] [--mode local|ci] [--set KEY=VALUE ...]

  --base     the PR's base commit (the config and the signal commands are read from it)
  --head     the PR's head commit
  --branch   the PR's source branch name (for the `break` branch type); optional
  --mode     local (default) or ci: in ci, overrides that loosen the rules are refused
  --set      a prompt override for this run: KEY=VALUE, KEY+=VALUE (add), KEY-=VALUE (remove)

Prints one JSON object (schema triage-signals/v1) with the effective settings, the overrides
(applied or refused), the diff stats, and one reason per rule that fired. Exit 0 when it ran, 2 on an
internal error. Any reason means the PR needs a human: the model cannot remove these reasons.

Other scripts import it: effective_settings(), apply_overrides(), compute().
"""
import argparse
import fnmatch
import json
import os
import re
import stat
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SKILLS = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(SKILLS, "sdlc-config", "scripts"))
sys.path.insert(0, os.path.join(SKILLS, "sdlc-pr-review", "scripts"))
import sdlc_config  # noqa: E402
import paired_files  # noqa: E402

try:
    from pr_review_checks import SECRET  # one secret pattern for review and triage
except Exception:  # noqa: BLE001 - keep triage running if the review script cannot load
    SECRET = re.compile(
        r"(password|passwd|secret|api[_-]?key|token|bearer|private[_-]?key)\s*[:=]\s*['\"][^'\"\s]{8,}['\"]",
        re.IGNORECASE)

# Categories every project has. A project may add categories; it can never remove these.
BASE_CATEGORIES = ("security", "breaking_change", "data_loss", "business_critical", "architecture",
                   "invariant", "rules_change", "infra", "size", "provenance", "behavior_drift")
# Categories the model answers for (Layer 3).
JUDGMENT_CATEGORIES = ("security", "breaking_change", "data_loss", "business_critical", "architecture",
                       "invariant", "behavior_drift")

# Path defaults. A project adds to them in triage.paths.<category>; the defaults always stay.
DEFAULT_PATHS = {
    "security": [r"(^|/)(auth|authn|authz|oauth|sso|session|sessions|acl|rbac)(/|\.|_|$)",
                 r"permission", r"(^|/)polic(y|ies)(/|\.)", r"\.policy$"],
    "public_api": [r"(^|/)openapi[^/]*\.(ya?ml|json)$", r"(^|/)swagger[^/]*\.(ya?ml|json)$",
                   r"\.proto$", r"\.graphqls?$"],
    "migrations": [r"(^|/)(migrations?|migrate)/", r"(^|/)alembic/versions/"],
    "business_critical": [],
    "infra": [r"(^|/)Dockerfile[^/]*$", r"(^|/)docker-compose[^/]*\.ya?ml$", r"\.tf$",
              r"(^|/)(helm|k8s|kubernetes|deploy|terraform)/"],
    "ci_config": [],
    "safe": [],
}
# Always on, whatever paths.safe says.
CI_FILES = [r"^\.github/workflows/", r"^\.gitlab-ci\.yml$", r"^\.gitlab/ci/", r"^bitbucket-pipelines\.yml$",
            r"^azure-pipelines[^/]*\.ya?ml$", r"(^|/)Jenkinsfile$", r"^\.circleci/", r"^\.buildkite/",
            r"^\.drone\.ya?ml$", r"^\.travis\.yml$"]
RULES_FILES = [r"(^|/)AGENTS\.md$", r"(^|/)CLAUDE\.md$", r"^(\.agents/sdlc\.yaml|\.sdlc\.yaml|\.claude/sdlc\.yaml)$",
               r"(^|/)CODEOWNERS$", r"^\.github/copilot-instructions\.md$"]
MANIFESTS = ["go.mod", "Cargo.toml", "pyproject.toml", "requirements*.txt", "setup.[p]y", "setup.cfg", "Pipfile",
             "Gemfile", "*.gemspec", "pom.xml", "build.gradle", "build.gradle.kts", "composer.json", "*.csproj",
             "mix.exs", "pubspec.yaml", "Package.swift"]
LOCKFILES = ["package-lock.json", "yarn.lock", "pnpm-lock.yaml", "Cargo.lock", "go.sum", "poetry.lock",
             "Gemfile.lock", "composer.lock", "uv.lock", "Pipfile.lock"]
NPM_DEP_KEYS = ("dependencies", "devDependencies", "peerDependencies", "optionalDependencies")
DESTRUCTIVE_SQL = re.compile(
    r"\b(DROP\s+(TABLE|COLUMN|DATABASE|SCHEMA|INDEX)|TRUNCATE(\s+TABLE)?\s+\w|DELETE\s+FROM\s+\w+\s*;)", re.IGNORECASE)
BANG_SUBJECT = re.compile(r"^\w+(\([^)]*\))?!:")
REMOVED_REQ = re.compile(r"^##\s+REMOVED Requirements", re.IGNORECASE)

DEFAULTS = {
    "enabled": False, "auto_merge": False, "allow_suggestions": False, "require_up_to_date": False,
    "approve": True, "max_files": 20, "max_lines": 400, "business_rules": [], "trusted_authors": [],
    "stop_labels": ["do-not-merge", "wip"], "identities": [], "reviewers": {}, "signal_commands": [],
    "status_name": "sdlc/triage", "categories": [], "ignore_checks": [], "merge_when_checks_pass": True,
    "labels": {"human": "triage:human-review", "blocked": "triage:blocked", "auto": "triage:auto-merged"},
}
SIGNAL_TIMEOUT_DEFAULT, SIGNAL_TIMEOUT_MAX = 60, 300


class TriageError(Exception):
    pass


def git(root, *args, check=True):
    out = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    if check and out.returncode != 0:
        raise TriageError("git %s failed: %s" % (" ".join(args), out.stderr.strip()[:200]))
    return out.stdout


def config_at(root, sha):
    """The sdlc config as it is at commit sha (never the working tree). Returns (cfg, source)."""
    for rel in sdlc_config.CANDIDATES:
        out = subprocess.run(["git", "show", "%s:%s" % (sha, rel)], cwd=root, capture_output=True, text=True)
        if out.returncode == 0:
            fd, path = tempfile.mkstemp(suffix=".yaml")
            try:
                with os.fdopen(fd, "w", encoding="utf-8") as fh:
                    fh.write(out.stdout)
                cfg = sdlc_config._parse(path)  # noqa: SLF001 - shared parser
            finally:
                os.unlink(path)
            return (cfg if isinstance(cfg, dict) else {}), "%s:%s" % (sha[:12], rel)
    return {}, "none (defaults)"


def effective_settings(cfg):
    """The triage settings: defaults, then the triage section. Paths are defaults plus config."""
    t = dict(DEFAULTS)
    t["labels"] = dict(DEFAULTS["labels"])
    sec = sdlc_config.get(cfg, "triage", {}) or {}
    if not isinstance(sec, dict):
        sec = {}
    for key, val in sec.items():
        if key == "paths":
            continue
        if key == "labels" and isinstance(val, dict):
            t["labels"].update(val)
        elif val is not None:
            t[key] = val
    paths = sec.get("paths") if isinstance(sec.get("paths"), dict) else {}
    t["paths"] = {}
    t["config_paths"] = {}
    for cat in set(DEFAULT_PATHS) | set(paths):
        extra = [p for p in sdlc_config.as_list(paths.get(cat)) if isinstance(p, str)]
        t["config_paths"][cat] = extra
        t["paths"][cat] = list(DEFAULT_PATHS.get(cat, [])) + [p for p in extra if p not in DEFAULT_PATHS.get(cat, [])]
    t["categories"] = list(BASE_CATEGORIES) + [c for c in sdlc_config.as_list(t.get("categories"))
                                               if c not in BASE_CATEGORIES]
    return t


# ---------------------------------------------------------------- overrides

LIST_KEYS = ("business_rules", "stop_labels", "trusted_authors", "categories")
# For these lists, adding an entry loosens the rules; for every other list, adding tightens.
LOOSEN_ON_ADD = ("paths.safe", "trusted_authors")


def _value(raw):
    low = raw.strip().lower()
    if low in ("true", "yes", "on"):
        return True
    if low in ("false", "no", "off"):
        return False
    if low in ("none", "null", "off-limit", "unlimited"):
        return None
    if re.fullmatch(r"-?\d+", low):
        return int(low)
    return raw.strip()


def parse_override(text):
    m = re.fullmatch(r"\s*([a-z_]+(?:\.[a-z_]+)?)\s*(\+=|-=|=)\s*(.*)", text or "")
    if not m:
        raise TriageError("override %r is not KEY=VALUE, KEY+=VALUE, or KEY-=VALUE" % text)
    return m.group(1), m.group(2), m.group(3)


def apply_overrides(t, overrides, mode):
    """Apply prompt overrides to settings t. Returns the override records (applied or refused)."""
    records = []
    for text in overrides or []:
        key, op, raw = parse_override(text)
        val = _value(raw)
        rec = {"key": key, "op": op, "to": val if op == "=" else raw.strip(), "source": "prompt"}
        is_path = key.startswith("paths.")
        cat = key.split(".", 1)[1] if is_path else None
        direction, reason, apply_fn = None, None, None
        if key in ("max_files", "max_lines") and op == "=":
            cur = t.get(key)
            rec["from"] = cur
            if val is not None and not isinstance(val, int):
                reason = "not a number"
            else:
                direction = "tighten" if (val is not None and (cur is None or val < cur)) else "loosen"
                apply_fn = lambda k=key, v=val: t.__setitem__(k, v)  # noqa: E731
        elif key in ("allow_suggestions", "auto_merge", "require_up_to_date", "approve") and op == "=":
            rec["from"] = t.get(key)
            if not isinstance(val, bool):
                reason = "not true or false"
            else:
                loosen_when_true = key in ("allow_suggestions", "auto_merge")
                direction = "loosen" if (val if loosen_when_true else not val) else "tighten"
                if key == "approve":
                    direction = "tighten"  # approving or not never changes whether a human is needed
                apply_fn = lambda k=key, v=val: t.__setitem__(k, v)  # noqa: E731
        elif (is_path or key in LIST_KEYS) and op in ("+=", "-="):
            item = raw.strip()
            if is_path:
                if cat not in t["paths"] and cat not in DEFAULT_PATHS:
                    reason = "unknown path category %r" % cat
                else:
                    try:
                        re.compile(item)
                    except re.error as exc:
                        reason = "invalid regex: %s" % exc
            adds = op == "+="
            direction = ("loosen" if adds else "tighten") if key in LOOSEN_ON_ADD else ("tighten" if adds else "loosen")
            if not reason and not adds and is_path and item in DEFAULT_PATHS.get(cat, []):
                reason = "a base default cannot be removed"
            if not reason:
                def apply_fn(k=key, c=cat, i=item, a=adds):
                    target = t["paths"].setdefault(c, []) if c else t.setdefault(k, [])
                    if a and i not in target:
                        target.append(i)
                    elif not a and i in target:
                        target.remove(i)
        else:
            reason = "this key cannot be overridden from the prompt"
        rec["direction"] = direction
        if not reason and direction == "loosen" and mode == "ci":
            reason = "loosening is refused in CI"
        if key == "categories" and op == "-=":
            reason = reason or "a category cannot be removed"
        if reason:
            rec["applied"], rec["refused_because"] = False, reason
        else:
            apply_fn()
            rec["applied"] = True
        records.append(rec)
    return records


# ---------------------------------------------------------------- diff facts

def diff_facts(root, base, head):
    git(root, "cat-file", "-e", base + "^{commit}")
    git(root, "cat-file", "-e", head + "^{commit}")
    rng = "%s...%s" % (base, head)
    status = {}
    for line in git(root, "diff", "--name-status", "-M", rng).splitlines():
        parts = line.split("\t")
        if len(parts) >= 2:
            status[parts[-1]] = parts[0][0]
            if parts[0].startswith("R") and len(parts) == 3:
                status.setdefault(parts[1], "D")
    added_lines, removed_count, added_count = {}, 0, 0
    for line in git(root, "diff", "--numstat", rng).splitlines():
        parts = line.split("\t")
        if len(parts) == 3 and parts[0] != "-":
            name = parts[2]
            if not any(fnmatch.fnmatch(os.path.basename(name), lf) for lf in LOCKFILES):
                added_count += int(parts[0])
                removed_count += int(parts[1])
    cur = None
    for line in git(root, "diff", "-U0", "--diff-filter=d", rng).splitlines():
        if line.startswith("+++ "):
            cur = line[6:] if line.startswith("+++ b/") else None
            if cur:
                added_lines.setdefault(cur, [])
        elif cur and line.startswith("+") and not line.startswith("+++"):
            added_lines[cur].append(line[1:])
    commits = []
    for chunk in git(root, "log", "--format=%H%x1f%s%x1f%b%x1e", "%s..%s" % (base, head)).split("\x1e"):
        parts = chunk.strip("\n").split("\x1f")
        if len(parts) == 3:
            commits.append({"sha": parts[0], "subject": parts[1], "body": parts[2]})
    base_top = set(git(root, "ls-tree", "--name-only", base).split())
    files = sorted(status)
    stats = {"files": len([f for f in files if not any(fnmatch.fnmatch(os.path.basename(f), lf) for lf in LOCKFILES)]),
             "lines_added": added_count, "lines_removed": removed_count}
    return {"status": status, "files": files, "added": added_lines, "commits": commits,
            "base_top": base_top, "stats": stats}


def show(root, sha, path):
    out = subprocess.run(["git", "show", "%s:%s" % (sha, path)], cwd=root, capture_output=True, text=True)
    return out.stdout if out.returncode == 0 else None


# ---------------------------------------------------------------- signals

CHECKS = {
    "paths.security": "Confirm who can do what is unchanged, or that the change is intended.",
    "secret": "Confirm the value is not a real secret; move real secrets to the secret store.",
    "ci_config": "Confirm the CI change does not weaken a check or expose a secret.",
    "break_branch": "Confirm every consumer of the changed contract is updated, and the version bump is major.",
    "bang_commit": "Confirm every consumer of the changed contract is updated, and the version bump is major.",
    "breaking_body": "Confirm every consumer of the changed contract is updated, and the version bump is major.",
    "openspec_removed": "Confirm the removed requirements are really no longer needed by anyone.",
    "paths.public_api": "Confirm the contract change is backward compatible, or that consumers are updated.",
    "paths.migrations": "Confirm the migration is reversible and safe on production data.",
    "destructive_sql": "Confirm the statement cannot delete data that is still needed.",
    "paths.business_critical": "Confirm the business rule still holds for every case.",
    "critical_area": "Confirm the business rule still holds for every case.",
    "new_top_level": "Confirm the new top-level folder fits the architecture.",
    "npm_dependency": "Confirm the team accepts the new dependency.",
    "manifest": "Confirm each added or changed dependency is wanted.",
    "adr": "Confirm the team agrees with the new decision record.",
    "rules_file": "Confirm the change to the project rules is agreed.",
    "signal_command_file": "Confirm the change to the triage's own checks is agreed.",
    "paths.infra": "Confirm the infrastructure change is safe to deploy.",
    "size": "Review the whole change, or split it into smaller PRs.",
    "invariant_path": "Confirm the project invariant still holds.",
    "paired_files": "Confirm both sides of the paired files agree.",
}


def _match(patterns, path):
    for p in patterns:
        try:
            if re.search(p, path):
                return True
        except re.error:
            continue
    return False


def _reason(category, rule, files, what):
    files = sorted(files)
    return {"category": category, "source": "signal", "rule": rule,
            "location": files[0] if files else "", "files": files[:20],
            "what": what, "check": CHECKS.get(rule.split(":")[0], "Confirm this change is intended.")}


def _list(files, limit=5):
    shown = ", ".join("`%s`" % f for f in sorted(files)[:limit])
    return shown + (" and %d more" % (len(files) - limit) if len(files) > limit else "")


def run_signal_commands(root, t, base, head):
    reasons = []
    for cmd in t.get("signal_commands") or []:
        if not isinstance(cmd, dict):
            continue
        name = cmd.get("name") or cmd.get("run") or "signal command"
        category = cmd.get("category") if cmd.get("category") in t["categories"] else "security"
        timeout = cmd.get("timeout") if isinstance(cmd.get("timeout"), int) else SIGNAL_TIMEOUT_DEFAULT
        timeout = max(1, min(timeout, SIGNAL_TIMEOUT_MAX))

        def fail(cause):
            r = _reason(category, "signal_command:%s" % name, [cmd.get("run") or ""],
                        'Signal command "%s" failed: %s.' % (name, cause))
            r["check"] = 'Fix the signal command "%s", then run the triage again.' % name
            reasons.append(r)

        body = show(root, base, cmd.get("run") or "")
        if body is None:
            fail("`%s` does not exist at the base commit" % cmd.get("run"))
            continue
        fd, path = tempfile.mkstemp(prefix="sdlc-signal-")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                fh.write(body)
            os.chmod(path, stat.S_IRUSR | stat.S_IWUSR | stat.S_IXUSR)
            env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "SDLC_BASE_SHA": base,
                   "SDLC_HEAD_SHA": head, "SDLC_REPO_ROOT": root}
            try:
                out = subprocess.run([path], cwd=root, env=env, capture_output=True, text=True, timeout=timeout)
            except subprocess.TimeoutExpired:
                fail("it ran longer than %d s" % timeout)
                continue
            except OSError as exc:
                fail("it could not start (%s)" % exc)
                continue
        finally:
            os.unlink(path)
        if out.returncode != 0:
            fail("exit code %d" % out.returncode)
            continue
        found, bad = [], None
        for line in [ln for ln in out.stdout.splitlines() if ln.strip()]:
            try:
                obj = json.loads(line)
            except ValueError:
                bad = "a line is not valid JSON"
                break
            if not isinstance(obj, dict) or not all(isinstance(obj.get(k), str) and obj.get(k) for k in
                                                    ("category", "location", "what", "check")):
                bad = "a line misses category, location, what, or check"
                break
            if obj["category"] not in t["categories"]:
                bad = "unknown category %r" % obj["category"]
                break
            found.append({"category": obj["category"], "source": "signal", "rule": "signal_command:%s" % name,
                          "location": obj["location"], "files": [obj["location"].split(":")[0]],
                          "what": obj["what"], "check": obj["check"]})
        if bad:
            fail(bad)
        else:
            reasons.extend(found)
    return reasons


def compute(root, base, head, t, cfg, branch=None):
    """Return (reasons, stats) for the diff base...head with settings t."""
    d = diff_facts(root, base, head)
    files, status, added = d["files"], d["status"], d["added"]
    reasons = []
    p = t["paths"]

    def not_safe(f):
        return not _match(p.get("safe", []), f)

    def by_paths(cat_key, category):
        hit = [f for f in files if _match(p.get(cat_key, []), f) and not_safe(f)]
        if hit:
            reasons.append(_reason(category, "paths.%s" % cat_key, hit,
                                   "Changed files match `triage.paths.%s`: %s." % (cat_key, _list(hit))))

    # security
    by_paths("security", "security")
    secrets = [f for f, ls in added.items() if any(SECRET.search(x) for x in ls)]
    if secrets:
        reasons.append(_reason("security", "secret", secrets, "Possible hardcoded secret in %s." % _list(secrets)))
    ci = [f for f in files if _match(CI_FILES + p.get("ci_config", []), f)]
    if ci:
        reasons.append(_reason("security", "ci_config", ci, "CI configuration changed: %s." % _list(ci)))

    # breaking change
    if branch and re.match(r"^break[/-]", branch):
        reasons.append(_reason("breaking_change", "break_branch", [], "The branch type is `break`: `%s`." % branch))
    bang = [c for c in d["commits"] if BANG_SUBJECT.match(c["subject"])]
    if bang:
        reasons.append(_reason("breaking_change", "bang_commit", [],
                               "Commit %s has `!` in its subject: `%s`." % (bang[0]["sha"][:7], bang[0]["subject"])))
    body = [c for c in d["commits"] if re.search(r"BREAKING[ -]CHANGE", c["body"] + " " + c["subject"])]
    if body:
        reasons.append(_reason("breaking_change", "breaking_body", [],
                               "Commit %s says BREAKING CHANGE." % body[0]["sha"][:7]))
    root_dir = (sdlc_config.get(cfg, "openspec.root", "openspec") or "openspec").strip("/")
    removed = [f for f, ls in added.items() if f.startswith(root_dir + "/changes/") and f.endswith(".md")
               and any(REMOVED_REQ.match(x) for x in ls)]
    if removed:
        reasons.append(_reason("breaking_change", "openspec_removed", removed,
                               "The OpenSpec delta removes requirements: %s." % _list(removed)))
    by_paths("public_api", "breaking_change")

    # data loss
    mig = [f for f in files if _match(p.get("migrations", []), f)]
    if mig:
        reasons.append(_reason("data_loss", "paths.migrations", mig, "Migration files changed: %s." % _list(mig)))
    sql = [f for f, ls in added.items() if not f.endswith(".md") and any(DESTRUCTIVE_SQL.search(x) for x in ls)]
    if sql:
        reasons.append(_reason("data_loss", "destructive_sql", sql,
                               "Added lines with DROP, TRUNCATE, or DELETE without WHERE in %s." % _list(sql)))

    # business critical
    by_paths("business_critical", "business_critical")
    areas = [a for a in sdlc_config.as_list(sdlc_config.get(cfg, "review.critical_areas")) if isinstance(a, str)]
    area_hits = {}
    for f in files:
        if f.startswith(root_dir + "/"):
            for a in areas:
                slug = re.sub(r"[^a-z0-9]+", "-", a.lower()).strip("-")
                if slug and slug in f.lower():
                    area_hits.setdefault(a, []).append(f)
    for a, hit in sorted(area_hits.items()):
        reasons.append(_reason("business_critical", "critical_area:%s" % a, hit,
                               "The OpenSpec change touches the critical area \"%s\": %s." % (a, _list(hit))))

    # architecture
    new_top = sorted({f.split("/")[0] for f in files if "/" in f and status.get(f) in ("A", "R", "C")
                      and f.split("/")[0] not in d["base_top"]})
    if new_top:
        reasons.append(_reason("architecture", "new_top_level", new_top,
                               "New top-level folder: %s." % _list(new_top)))
    for f in [x for x in files if os.path.basename(x) == "package.json" and status.get(x) != "D"]:
        before, after = show(root, base, f), show(root, head, f)
        try:
            old = json.loads(before) if before else {}
            new = json.loads(after) if after else {}
            names = sorted({n for k in NPM_DEP_KEYS for n in (new.get(k) or {})} -
                           {n for k in NPM_DEP_KEYS for n in (old.get(k) or {})})
        except (ValueError, AttributeError):
            names = ["(package.json does not parse)"]
        if names:
            reasons.append(_reason("architecture", "npm_dependency", [f],
                                   "New dependencies in `%s`: %s." % (f, ", ".join("`%s`" % n for n in names[:8]))))
    man = [f for f in files if any(fnmatch.fnmatch(os.path.basename(f), m) for m in MANIFESTS)]
    if man:
        reasons.append(_reason("architecture", "manifest", man, "Dependency manifest changed: %s." % _list(man)))
    adr_path = (sdlc_config.get(cfg, "adr.path", "docs/adr") or "docs/adr").strip("/")
    adrs = [f for f in files if f.startswith(adr_path + "/") and status.get(f) == "A"]
    if adrs and sdlc_config.get(cfg, "adr.location", "repo") == "repo":
        reasons.append(_reason("architecture", "adr", adrs, "New decision record: %s." % _list(adrs)))

    # rules change
    rules = [f for f in files if _match(RULES_FILES, f)]
    if rules:
        reasons.append(_reason("rules_change", "rules_file", rules, "Project rules changed: %s." % _list(rules)))
    runs = {c.get("run") for c in t.get("signal_commands") or [] if isinstance(c, dict) and c.get("run")}
    sc = [f for f in files if f in runs]
    if sc:
        reasons.append(_reason("rules_change", "signal_command_file", sc,
                               "A triage signal command changed: %s." % _list(sc)))

    # infra
    by_paths("infra", "infra")

    # size
    st = d["stats"]
    lines = st["lines_added"] + st["lines_removed"]
    over = []
    if t.get("max_files") is not None and st["files"] > t["max_files"]:
        over.append("%d files (limit %d)" % (st["files"], t["max_files"]))
    if t.get("max_lines") is not None and lines > t["max_lines"]:
        over.append("%d changed lines (limit %d)" % (lines, t["max_lines"]))
    if over:
        reasons.append(_reason("size", "size", [], "The change is large: %s." % ", ".join(over)))

    # invariant
    tokens = set()
    for rule in sdlc_config.as_list(sdlc_config.get(cfg, "rules.invariants")):
        if isinstance(rule, str):
            tokens |= {tok.strip("`'\".,;:()") for tok in re.findall(r"[\w.`'\"/-]*/[\w./-]*", rule)}
    tokens = {tok.rstrip("/") for tok in tokens if len(tok.strip("/")) > 1}
    inv = [f for f in files if any(f == tok or f.startswith(tok + "/") for tok in tokens)]
    if inv:
        reasons.append(_reason("invariant", "invariant_path", inv,
                               "Files named in a project invariant changed: %s." % _list(inv)))
    for group in sdlc_config.as_list(sdlc_config.get(cfg, "rules.paired_files")):
        if isinstance(group, dict):
            touched, _notes = paired_files.touched_in_repo(root, base, head, group, files)
            if touched:
                reasons.append(_reason("invariant", "paired_files:%s" % (group.get("name") or "paired files"), touched,
                                       "Paired files changed (%s): %s." % (group.get("name") or "group", _list(touched))))

    reasons += run_signal_commands(root, t, base, head)
    return reasons, st


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--base", required=True)
    ap.add_argument("--head", required=True)
    ap.add_argument("--branch")
    ap.add_argument("--mode", choices=["local", "ci"], default="local")
    ap.add_argument("--set", dest="overrides", action="append", default=[])
    args = ap.parse_args(argv)
    try:
        root = sdlc_config.repo_root()
        cfg, source = config_at(root, args.base)
        t = effective_settings(cfg)
        records = apply_overrides(t, args.overrides, args.mode)
        reasons, stats = compute(root, args.base, args.head, t, cfg, args.branch)
    except (TriageError, ValueError, RuntimeError) as exc:
        print(json.dumps({"schema": "triage-signals/v1", "error": str(exc)}))
        return 2
    print(json.dumps({"schema": "triage-signals/v1", "base_sha": args.base, "head_sha": args.head,
                      "config_source": source, "overrides": records, "stats": stats, "reasons": reasons},
                     indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
