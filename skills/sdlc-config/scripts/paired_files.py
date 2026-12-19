#!/usr/bin/env python3
"""Decide which sides of a rules.paired_files group a diff touched.

A side is a path string (the whole file) or a mapping { path, section }, where section is a
Markdown heading line such as "## Skills". A scoped side counts as touched only when a changed
line falls inside that section: from the heading to the line before the next heading of the same
or a higher level, or to the end of the file. Lines inside ``` or ~~~ fences are never headings.

Removed lines are matched against the section in the old (merge-base) version, added lines
against the section in the new (head) version. When a changed file exists in a version but the
heading is not in it, the whole file counts (fail closed) and a note says so.

Used by sdlc-pr-review (pr_review_checks.py) and sdlc-pr-triage (triage_signals.py).
"""
import re
import subprocess

HEADING = re.compile(r"^(#{1,6})[ \t]+\S")
FENCE = re.compile(r"^[ \t]{0,3}(`{3,}|~{3,})")
HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


def sides(group):
    """[(path, section or None)] for a paired-files group; a string means the whole file."""
    out = []
    for item in (group or {}).get("files") or []:
        if isinstance(item, dict):
            path = str(item.get("path") or "").strip()
            section = str(item.get("section") or "").strip() or None
        else:
            path, section = str(item).strip(), None
        if path:
            out.append((path, section))
    return out


def _headings(text):
    """[(line number, level, stripped line)] for Markdown ATX headings outside fenced code."""
    found, fence = [], None
    for n, line in enumerate(text.splitlines(), 1):
        m = FENCE.match(line)
        if m:
            mark = m.group(1)
            if fence is None:
                fence = mark[0] * len(mark)
            elif mark[0] == fence[0] and len(mark) >= len(fence):
                fence = None
            continue
        if fence is None:
            h = HEADING.match(line)
            if h:
                found.append((n, len(h.group(1)), line.strip()))
    return found


def section_range(text, heading):
    """(first, last) 1-based lines of the section that starts at heading, or None if not found."""
    if text is None:
        return None
    want = heading.strip()
    heads = _headings(text)
    for i, (n, level, line) in enumerate(heads):
        if line == want:
            last = len(text.splitlines())
            for n2, level2, _ in heads[i + 1:]:
                if level2 <= level:
                    last = n2 - 1
                    break
            return n, last
    return None


def hunks(diff_text):
    """{path: [(old_start, old_count, new_start, new_count)]} from `git diff -U0` output."""
    out, cur = {}, None
    for line in (diff_text or "").splitlines():
        if line.startswith("diff --git "):
            cur = None
        elif line.startswith("--- a/"):
            cur = line[6:]
        elif line.startswith("+++ b/"):
            cur = line[6:]
        elif cur and line.startswith("@@"):
            m = HUNK.match(line)
            if m:
                a, b, c, d = m.groups()
                out.setdefault(cur, []).append(
                    (int(a), 1 if b is None else int(b), int(c), 1 if d is None else int(d)))
    return out


def _overlaps(start, count, rng):
    return count > 0 and rng is not None and start <= rng[1] and start + count - 1 >= rng[0]


def touched_sides(group, changed, file_hunks, old_text, new_text):
    """Return (touched paths, notes) for one group.

    changed: paths in the diff. file_hunks: output of hunks(). old_text / new_text: callables
    path -> file text, or None when the file does not exist in that version.
    """
    changed = set(changed)
    touched, notes = [], []
    for path, section in sides(group):
        if path not in changed:
            continue
        if section is None:
            touched.append(path)
            continue
        old, new = old_text(path), new_text(path)
        old_r, new_r = section_range(old, section), section_range(new, section)
        if (old is not None and old_r is None) or (new is not None and new_r is None):
            touched.append(path)
            notes.append('section "%s" not found in `%s`, so the whole file counts' % (section, path))
            continue
        if any(_overlaps(a, b, old_r) or _overlaps(c, d, new_r) for a, b, c, d in file_hunks.get(path, [])):
            touched.append(path)
        else:
            notes.append('`%s` changed outside "%s"' % (path, section))
    return touched, notes


def _git(root, *args):
    out = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    return out.stdout if out.returncode == 0 else None


def touched_in_repo(root, base, head, group, changed):
    """Run git for the diff base...head and return touched_sides() for one group."""
    scoped = [p for p, s in sides(group) if s and p in set(changed)]
    if not scoped:
        return touched_sides(group, changed, {}, lambda p: None, lambda p: None)
    old_rev = (_git(root, "merge-base", base, head) or "").strip() or base
    file_hunks = hunks(_git(root, "diff", "-U0", old_rev, head, "--", *scoped))
    return touched_sides(group, changed, file_hunks,
                         lambda p: _git(root, "show", "%s:%s" % (old_rev, p)),
                         lambda p: _git(root, "show", "%s:%s" % (head, p)))
