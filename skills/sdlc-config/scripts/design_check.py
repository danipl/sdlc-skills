#!/usr/bin/env python3
"""Check a Design Review against references/design-review.md.

Usage:
  design_check.py design FILE [--blast-radius done]   the "## Design Review" part of a design.md
  design_check.py report FILE                          the "## 4. Design Review" section of a kickoff report
  design_check.py proposal FILE DESIGN.md...           an epic proposal against the design.md of each subtask

"design" checks the fixed sections, their tables, the interface code blocks, SOLID results, reuse
decisions, and the blast radius block. With "--blast-radius done" (the user chose the analysis), the
blast radius result table is required.
"report" checks the summary section of the chat report and that a recommended blast radius is offered
as an option at the approval stop.
"proposal" checks that an epic proposal offers a "Blast radius" option when any design.md recommends one.

Prints one line per problem: "ERROR <line>: <message>" or "WARN <line>: <message>".
Last line: "RESULT PASS" or "RESULT FAIL" (exit 1 on FAIL). Warnings do not fail.
Standard library only.
"""
import argparse
import re
import sys

SECTIONS = [
    "Code paths",
    "State machines",
    "Interfaces and implementations",
    "SOLID and patterns",
    "Reuse",
    "Blast radius",
]
NA = re.compile(r"^N/A — \S")
HEADERS = {
    "State machines": ["State machine", "Where", "Status", "States added / removed",
                       "Transitions added / removed / changed", "Who reads it"],
    "Interfaces and implementations": ["Interface", "Where", "Status", "Implementations", "Callers"],
    "SOLID and patterns": ["Rule", "Result", "Evidence"],
    "Reuse": ["New structure", "Existing candidates (how you searched)", "Decision", "Reason"],
    "Blast radius": ["Area", "Dependents", "Tests", "Risk", "Mitigation"],
}
INTERFACE_STATUS = ("New", "Changed", "New implementation")
SOLID_RULES = ["S", "O", "L", "I", "D"]
REUSE_DECISIONS = ("Reuse", "Extend", "New")
RISKS = ("High", "Medium", "Low")
BLAST_NOT_RUN = re.compile(r"^(Not run — no trigger|Not run — recommended: \S.*)$")
REPORT_BULLETS = ["State machines", "Interfaces", "SOLID", "Patterns", "Reuse", "Blast radius"]
BLAST_REPORT = re.compile(r"^(Not run — no trigger|Recommended: \S.*|Done: \d+ High, \d+ Medium risk areas.*)$")


class Checker:
    def __init__(self, lines):
        self.lines = lines
        self.problems = []

    def err(self, n, msg):
        self.problems.append(("ERROR", n, msg))

    def warn(self, n, msg):
        self.problems.append(("WARN", n, msg))

    def finish(self):
        for level, n, msg in sorted(self.problems, key=lambda p: (p[1], p[0])):
            print("%s %d: %s" % (level, n, msg))
        failed = any(p[0] == "ERROR" for p in self.problems)
        print("RESULT FAIL" if failed else "RESULT PASS")
        return 1 if failed else 0


def find_heading(lines, pattern, start=0, end=None):
    end = len(lines) if end is None else end
    for i in range(start, end):
        if re.match(pattern, lines[i]) and not in_fence(lines, i):
            return i
    return None


def block_end(lines, start, level):
    """Index of the next heading of the same or a higher level after start."""
    for i in range(start + 1, len(lines)):
        m = re.match(r"^(#+)\s", lines[i])
        if m and len(m.group(1)) <= level and not in_fence(lines, i):
            return i
    return len(lines)


_FENCE_CACHE = [None, None]  # [the list of lines, its mask]


def in_fence(lines, idx):
    """True when line idx is inside a code fence. The mask is built once per list of lines."""
    if _FENCE_CACHE[0] is not lines:
        mask, fence = [], None
        for line in lines:
            mask.append(fence is not None)
            m = re.match(r"^\s*(```+|~~~+)", line)
            if m:
                fence = None if fence and line.strip().startswith(fence) else (fence or m.group(1))
        _FENCE_CACHE[:] = [lines, mask]
    return _FENCE_CACHE[1][idx]


def content(lines, start, end):
    """(line_no, text) of non-empty lines, 1-based."""
    return [(i + 1, lines[i]) for i in range(start, end) if lines[i].strip()]


def tables(lines, start, end):
    """Markdown tables outside code fences: list of (header_line_no, header_cells, [(line_no, cells)])."""
    found, i, fence = [], start, None
    while i < end:
        line = lines[i]
        m = re.match(r"^\s*(```+|~~~+)", line)
        if m:
            fence = None if fence and line.strip().startswith(fence) else (fence or m.group(1))
            i += 1
            continue
        if not fence and line.lstrip().startswith("|") and i + 1 < end and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
            header = cells(line)
            rows, j = [], i + 2
            while j < end and lines[j].lstrip().startswith("|"):
                rows.append((j + 1, cells(lines[j])))
                j += 1
            found.append((i + 1, header, rows))
            i = j
            continue
        i += 1
    return found


def cells(line):
    """Split a table row on unescaped pipes; an escaped pipe (\\|) stays inside its cell."""
    inner = re.sub(r"^\||(?<!\\)\|$", "", line.strip())
    return [c.strip() for c in re.split(r"(?<!\\)\|", inner)]


def fences(lines, start, end):
    """Code fences: list of (line_no, info_string, body_lines)."""
    found, i = [], start
    while i < end:
        m = re.match(r"^\s*(```+|~~~+)\s*(\S*)", lines[i])
        if m:
            mark, info, body, j = m.group(1), m.group(2), [], i + 1
            while j < end and not lines[j].strip().startswith(mark):
                body.append(lines[j])
                j += 1
            found.append((i + 1, info, body))
            i = j + 1
            continue
        i += 1
    return found


def one_table(c, section, start, end):
    found = tables(c.lines, start, end)
    want = HEADERS[section]
    for n, header, rows in found:
        if header == want:
            if not rows:
                c.err(n, "%s: the table has no rows (write 'N/A — <reason>' instead)" % section)
            return rows
    c.err(start + 1, "%s: missing table '| %s |'" % (section, " | ".join(want)))
    return None


NODE_OPEN = {"[[": "]]", "[(": ")]", "((": "))", "([": "])", "{{": "}}", "[": "]", "(": ")", "{": "}", ">": "]"}
# A node id, then a shape opener. ">" (asymmetric shape) only right after an id without "-" or "=",
# so arrows such as "-->" and "==>" never match.
NODE_RE = re.compile(r"\b[A-Za-z_][\w-]*\s*(\[\[|\[\(|\(\(|\(\[|\{\{|\[|\(|\{)|\b[A-Za-z_]\w*(>)(?!>)")
# Text on an edge: "A -- text --> B", "A == text ==> B", "A -. text .-> B", "A -->|text| B".
EDGE_TEXT_RE = re.compile(r"(?:--|==|-\.)\s+[^\n]*?\s+(?:-->|---|==>|===|\.->|-\.-)|\|[^|]*\|")


def unquoted_labels(body_lines):
    """(index, label) of flowchart node labels with brackets or braces and no double quotes."""
    bad = []
    for idx, raw in enumerate(body_lines):
        line = raw.strip()
        if not line or line.startswith(("%%", "classDef", "class ", "style ", "linkStyle", "click ")):
            continue
        line = re.sub(r'"[^"]*"', '""', line)  # quoted labels are safe
        line = EDGE_TEXT_RE.sub(" --> ", line)  # edge text is not a node label
        for m in NODE_RE.finditer(line):
            opener = m.group(1) or m.group(2)
            rest = line[m.end():]
            if rest.startswith('"'):
                continue
            close = rest.find(NODE_OPEN[opener])
            label = rest if close < 0 else rest[:close]
            if re.search(r"[(){}]", label):
                bad.append((idx, label.strip()))
    return bad


def check_code_paths(c, start, end):
    blocks = fences(c.lines, start, end)
    mermaid = [b for b in blocks if b[1] == "mermaid"]
    if not mermaid:
        c.err(start + 1, "Code paths: missing a fenced 'mermaid' diagram")
    else:
        body = "\n".join(mermaid[0][2])
        if not re.search(r"\b(flowchart|graph|sequenceDiagram)\b", body):
            c.err(mermaid[0][0], "Code paths: use a 'flowchart' or 'sequenceDiagram'")
        if not re.search(r"\(\S+\.\w+\)|\b\S+/\S+\.\w+", body):
            c.err(mermaid[0][0], "Code paths: name nodes with the real symbol and file, e.g. 'OrderService.place (src/orders/service.ts)'")
        if not re.search(r"\bNEW\b|\bCHANGED\b|classDef\s+(new|changed)", body):
            c.err(mermaid[0][0], "Code paths: mark new and changed nodes (NEW / CHANGED or classDef new / changed)")
        for n, _, block in mermaid:
            if re.search(r"^\s*(flowchart|graph)\b", "\n".join(block), re.M):
                for idx, label in unquoted_labels(block):
                    c.err(n + 1 + idx, "Code paths: quote node labels that contain brackets or braces, e.g. A[\"%s\"]" % label)
    text = [b for b in blocks if b[1] == "text"]
    if not text or not any(re.match(r"^\d+\.\s+\S.*:\s+\S", l) for l in text[0][2]):
        c.err(start + 1, "Code paths: missing the plain-text path list ('1. <path name>: A → B → C') in a 'text' block")


def check_state_machines(c, start, end):
    rows = one_table(c, "State machines", start, end)
    for n, row in rows or []:
        if len(row) == 6 and row[2] not in ("New", "Changed"):
            c.err(n, "State machines: Status must be 'New' or 'Changed'")
        if len(row) == 6 and not row[5]:
            c.err(n, "State machines: 'Who reads it' is empty")
    if rows and any(r[2] == "Changed" for _, r in rows if len(r) == 6):
        if not any(b[1] == "mermaid" and "stateDiagram" in "\n".join(b[2]) for b in fences(c.lines, start, end)):
            c.err(start + 1, "State machines: a changed machine needs a 'stateDiagram-v2' block")


def check_interfaces(c, start, end):
    rows = one_table(c, "Interfaces and implementations", start, end)
    names = []
    for n, row in rows or []:
        if len(row) != 5:
            c.err(n, "Interfaces: a row needs 5 cells")
            continue
        m = re.match(r"^`([^`]+)`$", row[0])
        if not m:
            c.err(n, "Interfaces: write the interface name in backticks")
            continue
        if row[2] not in INTERFACE_STATUS:
            c.err(n, "Interfaces: Status must be one of %s" % ", ".join(INTERFACE_STATUS))
        if not row[3] or not row[4]:
            c.err(n, "Interfaces: Implementations and Callers must not be empty")
        names.append((n, m.group(1), row[2]))
    heads = {}
    for i in range(start, end):
        m = re.match(r"^####\s+`([^`]+)`\s+\((new|changed|new implementation)\)\s*$", c.lines[i], re.I)
        if m and not in_fence(c.lines, i):
            heads[m.group(1)] = (i, m.group(2).lower())
    for n, name, status in names:
        if name not in heads:
            c.err(n, "Interfaces: '%s' has no '#### `%s` (%s)' heading with a code block" % (name, name, status.lower()))
            continue
        i, _ = heads[name]
        blocks = fences(c.lines, i + 1, block_end(c.lines, i, 4))
        if not blocks:
            c.err(i + 1, "Interfaces: '%s' has no code block" % name)
        elif status == "Changed" and blocks[0][1] != "diff":
            c.err(blocks[0][0], "Interfaces: changed interface '%s' needs a 'diff' block" % name)
    listed = {name for _, name, _ in names}
    for name, (i, _) in heads.items():
        if name not in listed:
            c.err(i + 1, "Interfaces: code block for '%s' has no row in the table" % name)


def check_solid(c, start, end):
    rows = one_table(c, "SOLID and patterns", start, end)
    seen = []
    for n, row in rows or []:
        if len(row) != 3:
            c.err(n, "SOLID: a row needs 3 cells")
            continue
        rule, result, evidence = row
        seen.append(rule)
        if rule not in SOLID_RULES:
            c.err(n, "SOLID: Rule must be one of S, O, L, I, D")
        if result == "Violation":
            c.err(n, "SOLID: unjustified violation of %s: fix the design or add a decision and write 'Violation (justified)'" % rule)
        elif result == "Violation (justified)":
            if not re.search(r"\bD\d+\b|[Dd]ecision", evidence):
                c.err(n, "SOLID: 'Violation (justified)' must link its decision in Decisions (e.g. 'see Decisions D3')")
        elif result != "Holds" and not NA.match(result):
            c.err(n, "SOLID: Result must be 'Holds', 'Violation (justified)', or 'N/A — <reason>'")
        if result in ("Holds", "Violation (justified)") and evidence in ("", "—", "-"):
            c.err(n, "SOLID: Evidence is empty for %s" % rule)
    if rows is not None and seen != SOLID_RULES:
        c.err(start + 1, "SOLID: the table needs one row per rule, in order S, O, L, I, D")
    if not any(re.match(r"^\*\*Patterns:\*\*\s+\S", l) for _, l in content(c.lines, start, end)):
        c.err(start + 1, "SOLID and patterns: missing '**Patterns:** <pattern — where — why, or None>'")


def check_reuse(c, start, end):
    for n, row in one_table(c, "Reuse", start, end) or []:
        if len(row) != 4:
            c.err(n, "Reuse: a row needs 4 cells")
            continue
        _, candidates, decision, reason = row
        if decision not in REUSE_DECISIONS:
            c.err(n, "Reuse: Decision must be Reuse, Extend, or New")
        if not candidates:
            c.err(n, "Reuse: say which candidates you found and how you searched (or 'none (<how>)')")
        elif not re.search(r"\(.+\)", candidates):
            c.err(n, "Reuse: say how you searched, in brackets, e.g. '(grep \"retry\")'")
        has_candidate = not candidates.lower().startswith("none")
        if decision == "New" and has_candidate and reason in ("", "—", "-"):
            c.err(n, "Reuse: 'New' while a candidate exists needs a reason")


def check_blast(c, start, end, done):
    body = [(n, l) for n, l in content(c.lines, start + 1, end)]
    not_run = [(n, l) for n, l in body if BLAST_NOT_RUN.match(l.strip())]
    has_table = any(h == HEADERS["Blast radius"] for _, h, _ in tables(c.lines, start, end))
    if done or has_table:
        rows = one_table(c, "Blast radius", start, end)
        for n, row in rows or []:
            if len(row) != 5:
                c.err(n, "Blast radius: a row needs 5 cells")
                continue
            if row[3] not in RISKS:
                c.err(n, "Blast radius: Risk must be High, Medium, or Low")
            if row[3] in ("High", "Medium") and row[4] in ("", "—", "-"):
                c.err(n, "Blast radius: a %s risk needs a mitigation" % row[3])
            if not row[2]:
                c.err(n, "Blast radius: Tests is empty (write 'none' when no test covers it)")
        if not any(re.match(r"^\*\*Outside this repository:\*\*\s+\S", l) for _, l in body):
            c.err(start + 1, "Blast radius: missing '**Outside this repository:** <clients, stored data, deploy order, or None>'")
        if not_run:
            c.err(not_run[0][0], "Blast radius: remove the 'Not run' line now that the analysis is done")
    elif len(not_run) != 1 or len(body) != 1:
        c.err(start + 1, "Blast radius: write exactly one line, 'Not run — no trigger' or 'Not run — recommended: <trigger>'")


def check_design(lines, blast_done):
    c = Checker(lines)
    top = find_heading(lines, r"^## Design Review\s*$")
    if top is None:
        c.err(1, "missing '## Design Review' (write 'N/A — <reason>' under it when the change is small)")
        return c.finish()
    end = block_end(lines, top, 2)
    first = content(lines, top + 1, end)
    if first and NA.match(first[0][1]) and find_heading(lines, r"^### ", top + 1, end) is None:
        if blast_done:
            c.err(first[0][0], "Design Review is N/A, but a blast radius was run: write the full review")
        return c.finish()
    order = []
    for name in SECTIONS:
        i = find_heading(lines, r"^### %s\s*$" % re.escape(name), top + 1, end)
        if i is None:
            c.err(top + 1, "missing section '### %s'" % name)
            continue
        order.append(i)
        s_end = block_end(lines, i, 3)
        body = content(lines, i + 1, s_end)
        if not body:
            c.err(i + 1, "%s: empty (write 'N/A — <reason>' when it does not apply)" % name)
            continue
        if NA.match(body[0][1]) and name not in ("Blast radius",):
            if name in ("Code paths", "SOLID and patterns"):
                c.err(body[0][0], "%s: cannot be N/A in a required Design Review" % name)
            continue
        {
            "Code paths": check_code_paths,
            "State machines": check_state_machines,
            "Interfaces and implementations": check_interfaces,
            "SOLID and patterns": check_solid,
            "Reuse": check_reuse,
        }.get(name, lambda c_, s, e: check_blast(c_, s, e, blast_done))(c, i, s_end)
    if order != sorted(order):
        c.err(top + 1, "sections must be in this order: %s" % ", ".join(SECTIONS))
    return c.finish()


def check_report(lines):
    c = Checker(lines)
    top = find_heading(lines, r"^## \d+\. Design Review\s*$")
    if top is None:
        optional = any(
            re.match(r"^\|\s*Design Review\s*\|\s*Optional\s*\|\s*$", line, re.I)
            for line in lines
        )
        if not optional:
            c.err(1, "missing '## <n>. Design Review' section (mark Design Review Optional in the facts table to omit it)")
        return c.finish()
    end = block_end(lines, top, 2)
    body = content(lines, top + 1, end)
    if body and NA.match(body[0][1]):
        return c.finish()
    if not body or not re.match(r"^Full detail: \[design\.md\]\(\S+\)", body[0][1]):
        c.err(top + 1, "first line must be 'Full detail: [design.md](<path>#design-review)' or 'N/A — <reason>'")
    bullets = {}
    for n, l in body:
        m = re.match(r"^- \*\*([^*]+):\*\*\s+(\S.*)$", l)
        if m:
            bullets[m.group(1)] = (n, m.group(2).strip())
    for name in REPORT_BULLETS:
        if name not in bullets:
            c.err(top + 1, "missing bullet '- **%s:** …'" % name)
    order = [bullets[b][0] for b in REPORT_BULLETS if b in bullets]
    if order != sorted(order):
        c.err(top + 1, "bullets must be in this order: %s" % ", ".join(REPORT_BULLETS))
    if "Blast radius" in bullets:
        n, value = bullets["Blast radius"]
        if not BLAST_REPORT.match(value):
            c.err(n, "Blast radius must be 'Not run — no trigger', 'Recommended: <trigger>', or 'Done: <n> High, <n> Medium risk areas'")
        elif value.startswith("Recommended:"):
            if not any(re.match(r"^\d+\.\s+\*\*Blast radius\*\*", l) for l in lines):
                c.err(n, "a recommended blast radius must be an option at the approval stop ('<n>. **Blast radius** — …')")
    if "Interfaces" in bullets:
        n, value = bullets["Interfaces"]
        if not re.match(r"^None\.?$", value, re.I):
            has_block = False
            for i in range(top + 1, end):
                m = re.match(r"^####\s+`([^`]+)`\s+\((new|changed|new implementation)\)\s*$", lines[i], re.I)
                if m and not in_fence(lines, i):
                    if fences(lines, i + 1, block_end(lines, i, 4)):
                        has_block = True
                        break
            if not has_block:
                c.err(n, "Interfaces: include each interface heading ('#### `Name` (new | changed | new implementation)') and code block from design.md section 3.3")
    if "SOLID" in bullets and re.search(r"\bviolation", bullets["SOLID"][1], re.I) and not re.search(r"\bD\d+\b|[Dd]ecision", bullets["SOLID"][1]):
        c.err(bullets["SOLID"][0], "SOLID: name the decision that justifies each violation")
    return c.finish()


def check_proposal(lines, designs):
    c = Checker(lines)
    offered = any(re.match(r"^\d+\.\s+\*\*Blast radius\*\*", l) for l in lines)
    for path, design in designs:
        if any(l.strip().startswith("Not run — recommended:") for l in design):
            if not offered:
                c.err(1, "%s recommends a blast radius: the proposal needs a numbered '**Blast radius**' option" % path)
    return c.finish()


def read(path):
    if path == "-":
        return sys.stdin.read().splitlines()
    with open(path, encoding="utf-8") as fh:
        return fh.read().splitlines()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["design", "report", "proposal"])
    ap.add_argument("file")
    ap.add_argument("designs", nargs="*", help="proposal mode: the design.md of each subtask")
    ap.add_argument("--blast-radius", choices=["done"], help="the user chose the blast radius analysis")
    args = ap.parse_args()
    try:
        lines = read(args.file)
        designs = [(p, read(p)) for p in args.designs]
    except OSError as exc:
        print("ERROR 1: cannot read %s (%s)" % (exc.filename or args.file, exc.strerror or exc))
        print("RESULT FAIL")
        return 1
    if args.mode == "design":
        return check_design(lines, args.blast_radius == "done")
    if args.mode == "proposal":
        return check_proposal(lines, designs)
    return check_report(lines)


if __name__ == "__main__":
    sys.exit(main())
