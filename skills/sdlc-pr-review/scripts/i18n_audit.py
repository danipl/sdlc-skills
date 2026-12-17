#!/usr/bin/env python3
"""i18n audit: every translation key used in changed source files must exist in each locale.

Usage: i18n_audit.py [base_ref]
Driven by the i18n section of .agents/sdlc.yaml:
  locales, locale_file ({locale} placeholder), source_dir, source_ext, key_patterns.
The dictionary may be nested JSON, or a source file (TS/JS/...) with "key": value pairs; for a
source file, nested object keys are joined with dots.

Checks only the source files the branch changed, against the dictionary as it is now.
Dynamic keys (template strings) cannot be checked: verify them by hand.
Exit 0 always; the last line is RESULT PASS or RESULT FAIL.
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "sdlc-config", "scripts")))
import sdlc_config  # noqa: E402

KEY_LINE = re.compile(r"""^\s*['"]?([A-Za-z0-9_.-]+)['"]?\s*:\s*(\{)?""")


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True).stdout


def flatten(obj, prefix=""):
    keys = set()
    if isinstance(obj, dict):
        for k, v in obj.items():
            full = "%s.%s" % (prefix, k) if prefix else k
            keys.add(full)
            keys |= flatten(v, full)
    return keys


def keys_from_source(text):
    """Collect dotted keys from a JS/TS object literal by tracking braces line by line."""
    keys, stack = set(), []
    for line in text.splitlines():
        m = KEY_LINE.match(line)
        if m:
            full = ".".join(stack + [m.group(1)])
            keys.add(full)  # only the full dotted key: a nested leaf must not satisfy t("leaf")
            if m.group(2) and "}" not in line[m.end():]:
                stack.append(m.group(1))
                continue
        closes = line.count("}") - line.count("{")
        for _ in range(max(0, closes)):
            if stack:
                stack.pop()
    return keys


def dict_keys(text, path):
    if not text:
        return set()
    if path.endswith(".json"):
        try:
            return flatten(json.loads(text))
        except ValueError:
            return set()
    return keys_from_source(text)


def main():
    root = sdlc_config.repo_root()
    os.chdir(root)
    cfg = sdlc_config.load(root)
    i18n = sdlc_config.get(cfg, "i18n", {}) or {}
    if not i18n.get("enabled"):
        print("i18n audit skipped: i18n.enabled is false")
        print("RESULT PASS")
        return 0
    base = sys.argv[1] if len(sys.argv) > 1 else "%s/%s" % (
        sdlc_config.get(cfg, "repo.remote", "origin"), sdlc_config.get(cfg, "repo.default_branch", "main"))
    src_dir = (i18n.get("source_dir") or ".").rstrip("/")
    exts = tuple(i18n.get("source_ext") or [".ts", ".tsx", ".js", ".jsx"])
    patterns = [re.compile(p) for p in (i18n.get("key_patterns") or [r"\bt\(\s*['\"]([A-Za-z0-9_.-]+)['\"]"])]
    locale_files = {loc: i18n.get("locale_file", "").replace("{locale}", loc) for loc in i18n.get("locales") or ["en"]}

    changed = [f for f in git("diff", "%s...HEAD" % base, "--name-only", "--diff-filter=d", "--", src_dir).split()
               if f.endswith(exts) and f not in locale_files.values()]
    used = set()
    for f in changed:
        try:
            text = open(f, encoding="utf-8").read()
        except OSError:
            continue
        for p in patterns:
            used |= set(p.findall(text))

    print("Changed source files checked: %d" % len(changed))
    print("Literal keys found: %d" % len(used))
    failed = False
    for loc, path in locale_files.items():
        try:
            now = dict_keys(open(path, encoding="utf-8").read(), path)
        except OSError:
            print("[%s] dictionary not found: %s" % (loc, path))
            failed = True
            continue
        misses = sorted(k for k in used if k not in now)
        print("[%s] %s: %d unresolved key(s)" % (loc, path, len(misses)))
        for k in misses:
            print("    " + k)
        failed = failed or bool(misses)
    print("RESULT FAIL" if failed else "RESULT PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
