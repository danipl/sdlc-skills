#!/usr/bin/env python3
"""Static review checks on a branch diff, driven by .agents/sdlc.yaml.

Usage: pr_review_checks.py [base_ref] [out_file]
  base_ref  default <repo.remote>/<repo.default_branch>
  out_file  Markdown report (default: print only)

Built-in checks:
  - new TODO / FIXME / XXX markers in added lines
  - possible hardcoded secrets in added lines (BLOCKER)
  - rules.paired_files: one side changed without the other (BLOCKER); a side may be
    { path, section } so only changes inside that Markdown section count (paired_files.py)
  - rules.commit_groups: a commit that mixes two groups (SUGGESTION)
Project checks: review.static_checks [{name, pattern, paths, exclude, severity}].

Prints a Markdown table. Always exits 0: the reviewer decides; the report is evidence.
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "sdlc-config", "scripts")))
import sdlc_config  # noqa: E402
import paired_files  # noqa: E402

SECRET = re.compile(
    r"(password|passwd|secret|api[_-]?key|token|bearer|private[_-]?key)\s*[:=]\s*['\"][^'\"\s]{8,}['\"]",
    re.IGNORECASE,
)
MARKER = re.compile(r"\b(TODO|FIXME|XXX)\b")
SKIP_FOR_MARKERS = ("openspec/", ".agents/", ".claude/")


def label(path, section):
    """How a paired-files side is named in the report."""
    return "`%s` (%s)" % (path, section) if section else "`%s`" % path


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True).stdout


def added_lines(base):
    """Return {path: [added line, ...]} for the diff base...HEAD."""
    out, cur = {}, None
    for line in git("diff", "%s...HEAD" % base, "-U0", "--diff-filter=d").splitlines():
        if line.startswith("+++ "):
            cur = line[6:] if line.startswith("+++ b/") else None
            if cur:
                out.setdefault(cur, [])
        elif cur and line.startswith("+") and not line.startswith("+++"):
            out[cur].append(line[1:])
    return out


def main():
    root = sdlc_config.repo_root()
    os.chdir(root)
    cfg = sdlc_config.load(root)
    remote = sdlc_config.get(cfg, "repo.remote", "origin")
    default = sdlc_config.get(cfg, "repo.default_branch", "main")
    base = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] else "%s/%s" % (remote, default)
    out_file = sys.argv[2] if len(sys.argv) > 2 else ""

    changed = [f for f in git("diff", "%s...HEAD" % base, "--name-only", "--diff-filter=d").split() if f]
    rows = []

    def row(name, severity, ok, details):
        status = "PASS" if ok else ("FAIL" if severity == "BLOCKER" else "WARN")
        rows.append("| %s | %s | %s | %s |" % (name, status, severity, details.replace("|", "\\|")))

    if not changed:
        rows.append("| Changed files | N/A | — | No changed files against `%s` |" % base)
    else:
        added = added_lines(base)

        marks = [(p, l.strip()) for p, ls in added.items() if not p.startswith(SKIP_FOR_MARKERS)
                 for l in ls if MARKER.search(l)]
        row("TODO / FIXME", "SUGGESTION", not marks,
            "%d new marker(s): %s" % (len(marks), "; ".join("`%s`" % p for p, _ in marks[:5])) if marks
            else "No new markers")

        secrets = sorted({p for p, ls in added.items() for l in ls if SECRET.search(l)})
        row("Secrets", "BLOCKER", not secrets,
            "Possible hardcoded secret in: %s" % ", ".join("`%s`" % p for p in secrets) if secrets
            else "No plaintext secrets found")

        for group in sdlc_config.get(cfg, "rules.paired_files", []) or []:
            if not isinstance(group, dict):
                continue
            files = [label(p, s) for p, s in paired_files.sides(group)]
            touched_paths, notes = paired_files.touched_in_repo(root, base, "HEAD", group, changed)
            touched = [label(p, s) for p, s in paired_files.sides(group) if p in touched_paths]
            ok = len(touched) in (0, len(files))
            details = ("Changed together: %s" % ", ".join(touched) if ok and touched
                       else "Not touched" if ok
                       else "Only %s changed; must change with %s" % (
                           ", ".join(touched), ", ".join(f for f in files if f not in touched)))
            row(group.get("name") or "Paired files", "BLOCKER", ok,
                details + ("" if not notes else " (%s)" % "; ".join(notes)))

        groups = sdlc_config.get(cfg, "rules.commit_groups", []) or []
        if groups:
            mixed = []
            for sha in git("rev-list", "--no-merges", "%s..HEAD" % base).split():
                files = git("show", "--name-only", "--format=", sha).split()
                hit = [g.get("name") for g in groups if any(re.search(g.get("paths", "$^"), f) for f in files)]
                if len(hit) > 1:
                    mixed.append("%s (%s)" % (sha[:7], " + ".join(hit)))
            row("Commit groups", "SUGGESTION", not mixed,
                "Commits mixing groups: %s" % ", ".join(mixed) if mixed else "No commit mixes groups")

        for check in sdlc_config.get(cfg, "review.static_checks", []) or []:
            raw = check.get("pattern") or check.get("search") or "$^"
            if isinstance(raw, list):  # older schema: a list of plain strings
                raw = "|".join(re.escape(str(x)) for x in raw) or "$^"
            pattern = re.compile(raw)
            paths = re.compile(check.get("paths") or ".")
            exclude = re.compile(check["exclude"]) if check.get("exclude") else None
            severity = (check.get("severity") or "SUGGESTION").upper()
            hits = sorted({p for p, ls in added.items()
                           if paths.search(p) and not (exclude and exclude.search(p))
                           and any(pattern.search(l) for l in ls)})
            row(check.get("name") or pattern.pattern, severity, not hits,
                "Found in: %s" % ", ".join("`%s`" % p for p in hits) if hits else "Clean")

    report = "\n".join([
        "# Static Review Checks (`%s...HEAD`, %d files)" % (base, len(changed)),
        "",
        "| Check | Result | Severity | Details |",
        "| :--- | :--- | :--- | :--- |",
        *rows,
    ])
    print(report)
    if out_file:
        os.makedirs(os.path.dirname(os.path.abspath(out_file)), exist_ok=True)
        with open(out_file, "w", encoding="utf-8") as fh:
            fh.write(report + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
