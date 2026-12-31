#!/usr/bin/env python3
"""Lint an sdlc output against references/output-standard.md.

Usage:
  output_lint.py --kind report|artifact|commit|step|pr|ticket [--landing] [FILE]   (FILE omitted or "-" = stdin)

Prints one line per problem: "ERROR <line>: <message>" or "WARN <line>: <message>".
Last line: "RESULT PASS" or "RESULT FAIL" (exit 1 on FAIL). Warnings do not fail.

--kind pr checks a pull request body: it needs non-empty Summary, Why, How, Design analysis,
Non-functional impact, and How to review & test sections (headings of level 2 to 4, case ignored),
requires structured design evidence in non-N/A Design analysis, warns on sdlc-* or OpenSpec mentions
in prose outside code blocks (respecting communication.allow), and runs the writing checks of
artifact.

--kind ticket checks a ticket body: it needs non-empty Problem, Goal, Scope, Out of Scope,
Functional & Non-Functional Requirements, Technical Context, and Definition of Done sections
(headings of level 2 to 4, case ignored), and runs the writing checks of artifact.

--kind commit --landing checks the title that lands on the default branch (a PR title or a squash
subject). When .agents/sdlc.yaml has release.mode: release_please, the subject must be a
Conventional Commit subject ("feat(PROJ-1): Add x"), because Release Please skips any other form.
Without --landing, commits on a ticket branch keep their own pattern ("[PROJ-1] Add x").

Lines between "<!-- lint-off -->" and "<!-- lint-on -->" are skipped (for text that quotes banned terms).
The required attribution line "🤖 Generated with [Claude Code](https://claude.com/claude-code)" is allowed.

Project additions (in .agents/sdlc.yaml):
  communication.banned_extra   [words or phrases]   more banned terms (ERROR)
  communication.allow          [words or phrases]   terms the project needs (removed from the lists)
Standard library only.
"""
import argparse
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
try:
    import sdlc_config  # noqa: E402
except Exception:  # noqa: BLE001 - linting works without a config
    sdlc_config = None

BANNED_WORDS = """delve delving leverage leveraging utilize utilizing robust seamless seamlessly
comprehensive crucial pivotal holistic streamline streamlines cutting-edge state-of-the-art game-changer
best-in-class world-class empower empowers elevate elevates unlock unlocks unleash embark realm
tapestry vibrant synergy paradigm meticulous meticulously intricate foster fosters bolster
showcase showcases testament ever-evolving effortless effortlessly supercharge revolutionize""".split()

BANNED_PHRASES = [
    "it's worth noting", "it is worth noting", "it is important to note", "it's important to note",
    "under the hood", "out of the box", "at the end of the day", "moving forward", "going forward",
    "dive into", "deep dive", "in today's", "navigate the complexities", "rest assured",
    "in today's landscape", "ever-changing landscape", "embark on a journey", "on this journey",
    "i hope this helps", "great question", "let me know if", "feel free to", "happy to help",
    "as an ai", "in conclusion", "to summarize", "without further ado", "i have successfully",
    "successfully completed",
]

WARN_PHRASES = {
    "should work": "unverified claim: say what you ran and what it printed",
    "should be fine": "unverified claim: say what you ran and what it printed",
    "looks good": "unverified claim: name the check and its result",
    "seems fine": "unverified claim: name the check and its result",
    "might possibly": "over-hedging",
    "could potentially": "over-hedging",
    "it may be the case": "over-hedging",
    "in order to": "use 'to'",
    "perfect": "hype: state the measured result",
    "flawless": "hype: state the measured result",
    "here is the": "padding: start with the content",
    "here's the": "padding: start with the content",
}

OPENERS = re.compile(r"^\s*(sure|certainly|absolutely|of course|great|awesome)\b[!,.]", re.I)
STATUS = ("DONE", "NEEDS YOUR DECISION", "BLOCKED", "FAILED", "IN PROGRESS")
TLDR = re.compile(r"^> \*\*TL;DR\*\* — (%s):\s+\S.*\*\*You need to:\*\*\s+\S" % "|".join(re.escape(s) for s in STATUS))
ALLOWED_EMOJI = set("✅❌❓⚠")
EMOJI = re.compile("[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F000-\U0001F2FF]")
PLACEHOLDER = re.compile(r"\{\{[^}]+\}\}|<(?:[A-Z][A-Za-z -]*|[a-z][a-z -]*[a-z])(?:\s[^<>\n]*)?>")
# The tool attribution line that commit and PR instructions require; allowed as written.
ATTRIBUTION = re.compile(r"^\s*🤖 Generated with \[Claude Code\]\(https://claude\.com/claude-code\)\s*$")
HTML_OK = re.compile(r"^</?(br|details|summary|sub|sup|kbd|img|a|b|i|code|pre|p|div|span)\b", re.I)


def strip_code(lines):
    """Yield (line_no, text) with fenced blocks removed and inline code blanked."""
    fence, off = None, False
    for i, line in enumerate(lines, 1):
        if "<!-- lint-off -->" in line:
            off = True
            continue
        if "<!-- lint-on -->" in line:
            off = False
            continue
        if off or ATTRIBUTION.match(line):
            continue
        m = re.match(r"^\s*(```+|~~~+)", line)
        if m:
            fence = None if fence and line.strip().startswith(fence) else (fence or m.group(1))
            continue
        if fence:
            continue
        yield i, re.sub(r"`[^`]*`", "``", line)


CONVENTIONAL = re.compile(r"^[a-z]+(\([^()\s]+\))?!?: \S")


def is_conventional(subject):
    """True for 'type(scope)!: text' with a lowercase type; scope and '!' are optional."""
    return bool(CONVENTIONAL.match(subject or ""))


def release_mode():
    if not sdlc_config:
        return None
    try:
        return sdlc_config.get(sdlc_config.load(), "release.mode")
    except Exception:  # noqa: BLE001 - linting works without a config
        return None


def load_project_terms():
    if not sdlc_config:
        return [], []
    try:
        cfg = sdlc_config.load()
    except Exception:  # noqa: BLE001
        return [], []
    comm = sdlc_config.get(cfg, "communication", {}) or {}
    return [t.lower() for t in comm.get("banned_extra") or []], [t.lower() for t in comm.get("allow") or []]


def check_decisions(lines, err):
    """Report kind only. Error when '## Decisions' is missing, or when its section has
    neither a table with a 'Made by' column nor a line starting with 'N/A —'."""
    starts = [i for i, l in enumerate(lines) if l.strip() == "## Decisions"]
    if not starts:
        err(1, "missing '## Decisions' section (a table, or 'N/A — no decisions')")
        return
    i = starts[0]
    section = []
    for l in lines[i + 1:]:
        if l.startswith("#") or l.startswith("**Next step:**") or l.startswith("**Recommendation:**"):
            break
        if l.strip():
            section.append(l.strip())
    table = section and section[0].startswith("|") and "made by" in section[0].lower()
    if not (table or (section and section[0].startswith("N/A —"))):
        err(i + 1, "'## Decisions' needs a table with a 'Made by' column, or 'N/A — <reason>'")


PR_SECTIONS = ("Summary", "Why", "How", "Design analysis", "Non-functional impact", "How to review & test")
TICKET_SECTIONS = (
    "Problem",
    "Goal",
    "Scope",
    "Out of Scope",
    "Functional & Non-Functional Requirements",
    "Technical Context",
    "Definition of Done",
)
SECTION_HEADING = re.compile(r"^#{2,4}\s+(.+?)\s*#*\s*$")
PR_NOISE_RE = re.compile(r"\b(sdlc-[a-z0-9-]+|openspec)\b", re.I)
DESIGN_EVIDENCE_RE = re.compile(
    r"(?:^\s*(?:```+|~~~+)|^\s*\|.+\|\s*$|\b(?:invariants?|decisions?|interfaces?|diagrams?|blast radius|solid|reuse)\b)",
    re.I,
)


def check_pr_noise(body, allow, warn):
    """PR kind only. Warn when prose outside code blocks mentions sdlc-* or OpenSpec,
    unless allowed in communication.allow."""
    for n, t in body:
        for m in PR_NOISE_RE.finditer(t):
            term = m.group(1)
            low = term.lower()
            if low in allow or (low.startswith("sdlc-") and "sdlc-*" in allow):
                continue
            warn(n, "process noise '%s': keep SDLC workflow terms out of PR descriptions" % term)


def _heading_spans(lines):
    """Return (heads, spans) for headings outside fenced code blocks."""
    fence, outside = None, []
    for i, l in enumerate(lines):
        m = re.match(r"^\s*(```+|~~~+)", l)
        if m:
            fence = None if fence and l.strip().startswith(fence) else (fence or m.group(1))
            continue
        if not fence:
            outside.append(i)
    return [i for i in outside if re.match(r"^#{1,6}\s", lines[i])]


def check_required_sections(lines, required, err):
    """Error when any required heading (level 2 to 4, case ignored) is missing or empty."""
    heads = _heading_spans(lines)
    for name in required:
        found = [i for i in heads for m in [SECTION_HEADING.match(lines[i])]
                 if m and m.group(1).strip().lower() == name.lower()]
        if not found:
            err(1, "missing '%s' section" % name)
            continue
        i = found[0]
        end = min([h for h in heads if h > i] or [len(lines)])
        if not any(lines[j].strip() for j in range(i + 1, end)):
            err(i + 1, "'%s' section is empty" % name)


def check_pr_design_analysis(lines, err):
    """PR kind only. Non-N/A Design analysis must include structured design evidence."""
    heads = _heading_spans(lines)
    found = [i for i in heads for m in [SECTION_HEADING.match(lines[i])]
             if m and m.group(1).strip().lower() == "design analysis"]
    if not found:
        return
    i = found[0]
    end = min([h for h in heads if h > i] or [len(lines)])
    section_lines = [lines[j] for j in range(i + 1, end) if lines[j].strip()]
    if not section_lines:
        return
    if re.match(r"^N/A\s*[—-]", section_lines[0].strip()):
        return
    if not any(DESIGN_EVIDENCE_RE.search(line) for line in section_lines):
        err(i + 1, "'Design analysis' needs structured evidence (diagram, diff/code block, table, or explicit invariants/decisions) or 'N/A — <reason>'")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kind", choices=["report", "artifact", "commit", "step", "pr", "ticket"], required=True)
    ap.add_argument("--template", action="store_true", help="placeholders allowed (checks skill templates)")
    ap.add_argument("--landing", action="store_true",
                    help="with --kind commit: the title that lands on the default branch (PR or squash title)")
    ap.add_argument("file", nargs="?", default="-")
    args = ap.parse_args()
    text = sys.stdin.read() if args.file == "-" else open(args.file, encoding="utf-8").read()
    lines = text.splitlines()
    problems = []

    def err(n, msg):
        problems.append(("ERROR", n, msg))

    def warn(n, msg):
        problems.append(("WARN", n, msg))

    extra, allow = load_project_terms()
    words = [w for w in BANNED_WORDS if w not in allow]
    phrases = [p for p in BANNED_PHRASES + extra if p not in allow]
    word_re = re.compile(r"\b((?:%s)(?:s|d|ed|ing)?)\b" % "|".join(re.escape(w) for w in words), re.I) if words else None

    body = list(strip_code(lines))
    in_table = lambda t: t.lstrip().startswith("|")  # noqa: E731

    for n, t in body:
        low = t.lower()
        if word_re:
            for m in word_re.finditer(t):
                err(n, "banned word '%s'" % m.group(1))
        for p in phrases:
            if p in low:
                err(n, "banned phrase '%s'" % p)
        for p, why in WARN_PHRASES.items():
            if p in low and p not in allow:
                warn(n, "'%s': %s" % (p, why))
        if OPENERS.match(t):
            err(n, "chatty opener")
        if re.search(r"[A-Za-z)]!(\s|$)", t):
            err(n, "exclamation mark")
        for ch in EMOJI.findall(t):
            if ch not in ALLOWED_EMOJI:
                err(n, "emoji '%s' (only ✅ ❌ ❓ ⚠️ in result tables)" % ch)
            elif not in_table(t):
                warn(n, "result emoji outside a table")
        for m in ([] if args.template else PLACEHOLDER.finditer(t)):
            if HTML_OK.match(m.group(0)):
                continue
            err(n, "unfilled placeholder %s" % m.group(0))
        if not in_table(t) and not t.lstrip().startswith(("#", ">")):
            for sentence in re.split(r"(?<=[.?;:])\s+", t):
                count = len(re.findall(r"[A-Za-z0-9][\w'-]*", sentence))
                if count > 30:
                    warn(n, "sentence of %d words (keep it under 30)" % count)
        if len(re.findall(r"\*\*[^*]+\*\*", t)) > 4 and not in_table(t):
            warn(n, "too much bold on one line")

    if args.kind == "report":
        content = [(n, l) for n, l in enumerate(lines, 1) if l.strip()]
        if not content or not re.match(r"^# \S.*: \S", content[0][1]):
            err(content[0][0] if content else 1, "first line must be '# <Report type>: [<ID>] <Title>'")
        tldr = [(n, l) for n, l in content if l.startswith("> **TL;DR**")]
        if not tldr:
            err(1, "missing TL;DR line")
        elif not TLDR.match(tldr[0][1]) and not (args.template and re.match(r"^> \*\*TL;DR\*\* — <[^>]+>:.*\*\*You need to:\*\*", tldr[0][1])):
            err(tldr[0][0], "TL;DR must be '> **TL;DR** — <%s>: <sentence>. **You need to:** <action>'" % " | ".join(STATUS))
        elif content.index(tldr[0]) > 2:
            err(tldr[0][0], "TL;DR must come right after the title")
        last = content[-1][1] if content else ""
        if not (last.startswith("**Next step:**") or last.startswith("**Recommendation:**")):
            err(content[-1][0] if content else 1, "last line must be '**Next step:** …' or '**Recommendation:** …'")
        for n, l in content:
            if l.startswith("**Recommendation:**") and " — " not in l:
                err(n, "recommendation needs ' — <reason>'")
        check_decisions(lines, err)
    elif args.kind == "commit":
        subject = lines[0] if lines else ""
        if len(subject) > 72:
            err(1, "subject is %d characters (max 72)" % len(subject))
        if subject.rstrip().endswith("."):
            err(1, "subject ends with a period")
        if re.search(r"(^|[:\]]\s*)(Added|Fixed|Updated|Removed|Changed|Implemented|Adds|Fixes|Updates)\b", subject):
            warn(1, "use the imperative mood (Add, Fix, Update)")
        if re.search(r"\bthis commit\b", text, re.I):
            warn(1, "do not write 'this commit'")
        if len(lines) > 1 and lines[1].strip():
            err(2, "leave a blank line after the subject")
        if args.landing and release_mode() == "release_please" and not is_conventional(subject):
            err(1, "landing title is not a Conventional Commit subject ('feat(PROJ-1): Add x'); "
                   "Release Please skips it (release.mode release_please)")
    elif args.kind == "pr":
        check_required_sections(lines, PR_SECTIONS, err)
        check_pr_design_analysis(lines, err)
        check_pr_noise(body, allow, warn)
    elif args.kind == "ticket":
        check_required_sections(lines, TICKET_SECTIONS, err)
    elif args.kind == "step":
        if any(l.startswith("> **TL;DR**") for l in lines):
            warn(1, "step messages do not start with a TL;DR")

    for level, n, msg in sorted(problems, key=lambda p: (p[1], p[0])):
        print("%s %d: %s" % (level, n, msg))
    failed = any(p[0] == "ERROR" for p in problems)
    print("RESULT FAIL" if failed else "RESULT PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
