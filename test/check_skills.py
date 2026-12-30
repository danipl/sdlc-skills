#!/usr/bin/env python3
"""Static quality gate for the skills in skills/. No network, no LLM.

Usage: python -I test/check_skills.py [REPO_ROOT]     (default: this repository)

Checks:
  frontmatter   SKILL.md starts with YAML frontmatter; name matches the folder and the Agent Skills
                name rules; description is set and within the length limit; only known keys;
                triggers is a list of unique, non-empty strings
  size          SKILL.md stays under MAX_SKILL_LINES lines (it is loaded whole into the agent's context)
  triggers      no trigger phrase belongs to two skills (case and accents ignored)
  links         every relative Markdown link in skills/ and README.md points to a file that exists
  paths         every references/, scripts/ or examples/ path named in skills/ and README.md exists
  skill names   every sdlc-* name mentioned in skills/ and README.md is a real skill
  catalog       README.md lists every skill
  scripts       every *.py name mentioned in skills/ is a real skill script; every script has a
                shebang and is named somewhere outside its own file
  part line     every SKILL.md has a 'Part: <Define|Execute|Evaluate>[, ...] · Guards: ...' line
                within 5 lines after its title
  vision        docs/VISION.md and skills/sdlc-config/references/principles.md exist, and README.md
                links to both
  diagram       the README mermaid diagram names every skill
  decision guard  sdlc-ticket-kickoff links ticket-decisions.md and names confirmed_decision

Prints one line per problem ("ERROR file:line: message" or "WARN ..."), as GitHub annotations when
GITHUB_ACTIONS is set. Last line: RESULT PASS or RESULT FAIL (exit 1 on FAIL). Warnings do not fail.
"""
import json
import os
import re
import sys
import unicodedata

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = os.path.join(ROOT, "skills")

MAX_SKILL_LINES = 200  # Keep SKILL.md as a compact router; move phase details/templates into references/
MAX_NAME = 64
TARGET_DESCRIPTION = 500  # Target description length for low always-on prompt overhead
MAX_DESCRIPTION = 1024  # Agent Skills spec limit; some agents skip a skill whose description is longer
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
KNOWN_KEYS = {
    # Agent Skills spec
    "name", "description", "license", "compatibility", "metadata", "allowed-tools",
    # Claude Code and other agents
    "user-invocable", "disable-model-invocation", "argument-hint", "model", "context", "agent",
    # this repository (human documentation)
    "triggers",
}
# sdlc-* words that are not skills
NOT_SKILLS = {"sdlc-skills"}
PART = r"(?:Define|Execute|Evaluate)"
PART_RE = re.compile(r"^Part: %s(?:, %s)? · Guards: \S" % (PART, PART))
PART_ORDER = ["Define", "Execute", "Evaluate"]
VISION = "docs/VISION.md"
PRINCIPLES = "skills/sdlc-config/references/principles.md"

LINK_RE = re.compile(r"\]\(([^)\s]+)\)")
PATH_RE = re.compile(
    r"(?<![\w/.-])((?:<config>/|(?:\.\./)+[a-z0-9-]+/|skills/[a-z0-9-]+/|[a-z0-9-]+/)?"
    r"(?:references|scripts|examples)/[A-Za-z0-9_.-]+\.(?:md|py|ya?ml|json|sh))"
)
SKILL_WORD_RE = re.compile(r"(?<![\w/.-])(sdlc-[a-z][a-z-]*[a-z])(?![\w-])")
SCRIPT_WORD_RE = re.compile(r"(?<![\w.-])([A-Za-z0-9_-]+\.py)\b")
TEXT_EXT = (".md", ".py", ".yaml", ".yml", ".json", ".sh")

problems = []


def rel(path):
    return os.path.relpath(path, ROOT)


def report(level, path, line, msg):
    problems.append((level, rel(path), line, msg))


def error(path, line, msg):
    report("ERROR", path, line, msg)


def warn(path, line, msg):
    report("WARN", path, line, msg)


def skill_dirs():
    return sorted(d for d in os.listdir(SKILLS) if os.path.isdir(os.path.join(SKILLS, d)) and not d.startswith("."))


def text_files():
    """README.md plus every text file under skills/."""
    out = [os.path.join(ROOT, "README.md")]
    for base, dirs, files in os.walk(SKILLS):
        dirs[:] = sorted(d for d in dirs if d != "__pycache__" and not d.startswith("."))
        out += [os.path.join(base, f) for f in sorted(files) if f.endswith(TEXT_EXT)]
    return out


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def normalize(phrase):
    text = unicodedata.normalize("NFKD", phrase.lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return " ".join(text.split())


def frontmatter(path, text):
    """Return (data, end_line) or (None, 0) after reporting the problem."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        error(path, 1, "SKILL.md must start with '---' YAML frontmatter")
        return None, 0
    for i, line in enumerate(lines[1:], 2):
        if line.strip() == "---":
            try:
                data = yaml.safe_load("\n".join(lines[1:i - 1]))
            except yaml.YAMLError as exc:
                error(path, 1, "frontmatter is not valid YAML: %s" % str(exc).splitlines()[0])
                return None, 0
            if not isinstance(data, dict):
                error(path, 1, "frontmatter must be a mapping (key: value)")
                return None, 0
            return data, i
    error(path, 1, "frontmatter has no closing '---'")
    return None, 0


def check_skill(name, triggers_seen):
    path = os.path.join(SKILLS, name, "SKILL.md")
    if not os.path.isfile(path):
        error(os.path.join(SKILLS, name), 0, "skill folder has no SKILL.md")
        return
    text = read(path)
    count = len(text.splitlines())
    if count > MAX_SKILL_LINES:
        error(path, MAX_SKILL_LINES, "SKILL.md has %d lines (max %d): move detail into references/" % (count, MAX_SKILL_LINES))

    data, _ = frontmatter(path, text)
    if data is None:
        return

    for key in sorted(set(data) - KNOWN_KEYS):
        error(path, 1, "unknown frontmatter key '%s' (known: %s)" % (key, ", ".join(sorted(KNOWN_KEYS))))

    fm_name = data.get("name")
    if not isinstance(fm_name, str) or not fm_name:
        error(path, 1, "frontmatter 'name' is missing")
    else:
        if fm_name != name:
            error(path, 1, "name '%s' does not match the folder '%s'" % (fm_name, name))
        if len(fm_name) > MAX_NAME or not NAME_RE.match(fm_name):
            error(path, 1, "name '%s' must be lowercase letters, digits and single hyphens, max %d" % (fm_name, MAX_NAME))

    desc = data.get("description")
    if not isinstance(desc, str) or not desc.strip():
        error(path, 1, "frontmatter 'description' is missing")
    else:
        if len(desc) > MAX_DESCRIPTION:
            error(path, 1, "description has %d characters (max %d)" % (len(desc), MAX_DESCRIPTION))
        elif len(desc) > TARGET_DESCRIPTION:
            warn(path, 1, "description has %d characters (target <=%d, max %d)" % (len(desc), TARGET_DESCRIPTION, MAX_DESCRIPTION))

    for key in ("user-invocable", "disable-model-invocation"):
        if key in data and not isinstance(data[key], bool):
            error(path, 1, "'%s' must be true or false" % key)
    if "metadata" in data and not isinstance(data["metadata"], dict):
        error(path, 1, "'metadata' must be a mapping")

    triggers = data.get("triggers")
    if triggers is None:
        return
    if not isinstance(triggers, list):
        error(path, 1, "'triggers' must be a list")
        return
    own = set()
    for t in triggers:
        if not isinstance(t, str) or not t.strip():
            error(path, 1, "trigger %r must be a non-empty string" % (t,))
            continue
        if t.lower() in own:
            error(path, 1, "trigger '%s' is listed twice" % t)
            continue
        own.add(t.lower())
        key = normalize(t)  # accent variants ('cierrala', 'ciérrala') may share one skill, not two
        other = triggers_seen.get(key)
        if other and other != name:
            error(path, 1, "trigger '%s' is also a trigger of %s" % (t, other))
        else:
            triggers_seen[key] = name


def resolve(path, target):
    """True when a relative path named in `path` exists from any place it can be read from."""
    if target.startswith("<config>/"):
        return os.path.exists(os.path.join(SKILLS, "sdlc-config", target[len("<config>/"):]))
    here = os.path.dirname(path)
    skill = None
    if path.startswith(SKILLS + os.sep):
        skill = os.path.join(SKILLS, os.path.relpath(path, SKILLS).split(os.sep)[0])
    bases = [here, skill, SKILLS, ROOT]
    return any(b and os.path.exists(os.path.normpath(os.path.join(b, target))) for b in bases)


def script_files():
    """{file name: [path, ...]} for every script under skills/*/scripts/."""
    out = {}
    for name in skill_dirs():
        sdir = os.path.join(SKILLS, name, "scripts")
        if os.path.isdir(sdir):
            for f in sorted(os.listdir(sdir)):
                if f.endswith((".py", ".sh")):
                    out.setdefault(f, []).append(os.path.join(sdir, f))
    return out


def check_references(names, scripts):
    mentioned = set()
    for path in text_files():
        text = read(path)
        is_md = path.endswith(".md")
        fence = False
        for n, line in enumerate(text.splitlines(), 1):
            if is_md and re.match(r"^\s*(```|~~~)", line):
                fence = not fence
            if is_md and not fence:
                for target in LINK_RE.findall(line):
                    if re.match(r"^([a-z]+:|#|<)", target) or "[" in target:
                        continue
                    target = target.split("#")[0]
                    if target and not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(path), target))):
                        error(path, n, "broken link: %s" % target)
            for word in SCRIPT_WORD_RE.findall(line):
                mentioned.add((path, word))
                if path.startswith(SKILLS + os.sep) and word not in scripts:
                    error(path, n, "no script named %s in skills/*/scripts/" % word)
            for target in PATH_RE.findall(line):
                if not resolve(path, target):
                    error(path, n, "path does not exist: %s" % target)
            for word in SKILL_WORD_RE.findall(line):
                if word not in names and word not in NOT_SKILLS:
                    error(path, n, "'%s' is not a skill in skills/" % word)
    return mentioned


def check_catalog(names):
    path = os.path.join(ROOT, "README.md")
    rows = [l for l in read(path).splitlines() if l.lstrip().startswith("|")]
    for name in names:
        if not any("`%s`" % name in r for r in rows):
            error(path, 0, "README.md skill table does not list `%s`" % name)


def check_part_lines(names):
    for name in names:
        path = os.path.join(SKILLS, name, "SKILL.md")
        if not os.path.isfile(path):
            continue
        lines = read(path).splitlines()
        fences = [i for i, l in enumerate(lines) if l.strip() == "---"]
        body = fences[1] + 1 if len(fences) > 1 and fences[0] == 0 else 0  # skip YAML frontmatter
        title = next((i for i in range(body, len(lines)) if lines[i].startswith("# ")), None)
        if title is None:
            error(path, 0, "SKILL.md has no '# ' title")
            continue
        found = [(i, l) for i, l in enumerate(lines[title + 1:title + 6], title + 1) if l.startswith("Part:")]
        if not found:
            error(path, title + 1, "no 'Part: <Define|Execute|Evaluate> · Guards: ...' line under the title")
            continue
        i, line = found[0]
        if not PART_RE.match(line):
            error(path, i + 1, "Part line must be 'Part: <Define|Execute|Evaluate>[, <part>] · Guards: <gate ids>'")
            continue
        parts = line[len("Part: "):].split(" · ")[0].split(", ")
        if len(parts) == 2 and PART_ORDER.index(parts[0]) >= PART_ORDER.index(parts[1]):
            error(path, i + 1, "Part line names its parts out of order (Define, Execute, Evaluate)")


def check_vision_files():
    readme = os.path.join(ROOT, "README.md")
    links = set(LINK_RE.findall(read(readme))) if os.path.isfile(readme) else set()
    for rel_path in (VISION, PRINCIPLES):
        if not os.path.isfile(os.path.join(ROOT, rel_path)):
            error(os.path.join(ROOT, rel_path), 0, "file is missing: it holds the vision of the project")
        if not any(l.split("#")[0] == rel_path for l in links):
            error(readme, 0, "README.md does not link to %s" % rel_path)


def check_diagram(names):
    readme = os.path.join(ROOT, "README.md")
    blocks = re.findall(r"```mermaid\n(.*?)```", read(readme), re.S)
    if not blocks:
        error(readme, 0, "README.md has no mermaid diagram")
        return
    text = "\n".join(blocks)
    for name in names:
        if not re.search(r"(?<![\w-])%s(?![\w-])" % re.escape(name), text):
            error(readme, 0, "README.md diagram does not name `%s`" % name)


def check_decision_guard():
    path = os.path.join(SKILLS, "sdlc-ticket-kickoff", "SKILL.md")
    if not os.path.isfile(path):
        return
    text = read(path)
    if "ticket-decisions.md" not in text:
        error(path, 0, "kickoff does not link ticket-decisions.md (confirmed decisions in tickets)")
    if "confirmed_decision" not in text:
        error(path, 0, "kickoff does not name the critical category confirmed_decision")


def check_step0(names):
    for name in names:
        if name == "sdlc-config":
            continue
        path = os.path.join(SKILLS, name, "SKILL.md")
        if not os.path.isfile(path):
            continue
        text = read(path)
        if "step0.md" not in text:
            error(path, 0, "SKILL.md does not link step0.md (Step 0 is mandatory)")
        ready_cmd = "sdlc_config.py ready --skill %s" % name
        if ready_cmd not in text:
            error(path, 0, "SKILL.md does not name '%s'" % ready_cmd)


def check_output_standard_and_decisions(names):
    for name in names:
        path = os.path.join(SKILLS, name, "SKILL.md")
        if not os.path.isfile(path):
            continue
        text = read(path)
        if "output-standard.md" not in text:
            error(path, 0, "SKILL.md does not reference output-standard.md")
        if "> **TL;DR**" in text and "## Decisions" not in text:
            error(path, 0, "SKILL.md has a report template ('> **TL;DR**') without a '## Decisions' section")


def _autonomy_gate_ids():
    path = os.path.join(SKILLS, "sdlc-config", "references", "autonomy.md")
    if not os.path.isfile(path):
        error(path, 0, "autonomy.md is missing (cannot validate gate IDs)")
        return set()
    text = read(path)
    m = re.search(r"^##\s+2\.\s+Gates\b(.*?)(?:^##\s+3\.|\Z)", text, re.M | re.S)
    if not m:
        error(path, 0, "autonomy.md has no '## 2. Gates' section")
        return set()
    return set(re.findall(r"^\|\s*`([a-z0-9_.]+)`\s*\|", m.group(1), re.M))


def check_gate_ids(names):
    valid_gates = _autonomy_gate_ids()
    if not valid_gates:
        return
    for name in names:
        path = os.path.join(SKILLS, name, "SKILL.md")
        if not os.path.isfile(path):
            continue
        lines = read(path).splitlines()
        for idx, line in enumerate(lines, 1):
            if line.startswith("Part:") and "Guards:" in line:
                guards_part = line.split("Guards:", 1)[1]
                for gate in re.findall(r"`([a-z0-9_.]+)`", guards_part):
                    if gate not in valid_gates:
                        error(path, idx, "unknown gate ID '%s' in Part line (not in autonomy.md section 2)" % gate)
                break


def check_living_spec_guards():
    for name in ("sdlc-ticket-kickoff", "sdlc-epic-delivery"):
        path = os.path.join(SKILLS, name, "SKILL.md")
        if os.path.isfile(path) and "output_lint.py --kind pr" not in read(path):
            error(path, 0, "%s does not reference 'output_lint.py --kind pr' (pr-description spec)" % name)
    audit_path = os.path.join(SKILLS, "sdlc-ticket-audit", "SKILL.md")
    if os.path.isfile(audit_path) and "ticket-decisions.md" not in read(audit_path):
        error(audit_path, 0, "sdlc-ticket-audit does not reference ticket-decisions.md (ticket-decisions spec)")


def check_eval_scenarios(names):
    scenarios_dir = os.path.join(ROOT, "test", "evals", "scenarios")
    fixtures_dir = os.path.join(ROOT, "test", "evals", "fixtures")
    if not os.path.isdir(scenarios_dir):
        return
    name_set = set(names)
    for fname in sorted(os.listdir(scenarios_dir)):
        if not fname.endswith(".json"):
            continue
        path = os.path.join(scenarios_dir, fname)
        try:
            data = json.loads(read(path))
        except (ValueError, OSError) as exc:
            error(path, 1, "invalid scenario JSON: %s" % str(exc).splitlines()[0])
            continue
        if not isinstance(data, dict):
            error(path, 1, "scenario JSON must be an object")
            continue
        fixture = data.get("fixture")
        if not isinstance(fixture, str) or not fixture.strip():
            error(path, 1, "scenario missing 'fixture' string")
        elif not os.path.isdir(os.path.join(fixtures_dir, fixture)):
            error(path, 1, "scenario fixture '%s' does not exist under test/evals/fixtures/" % fixture)
        assertions = data.get("assertions")
        if not isinstance(assertions, list) or len(assertions) == 0:
            error(path, 1, "scenario must have a non-empty 'assertions' list")
        skill = data.get("skill")
        if skill is not None:
            if not isinstance(skill, str) or skill not in name_set:
                error(path, 1, "scenario 'skill' '%s' is not a skill in skills/" % skill)


def check_scripts(scripts, mentioned):
    for f, paths in sorted(scripts.items()):
        for path in paths:
            if not read(path).startswith("#!"):
                error(path, 1, "script has no shebang line")
            if not any(base == f and p != path for p, base in mentioned):
                warn(path, 0, "no skill, reference or README names this script")


def check_autonomy_rules():
    autonomy_path = os.path.join(SKILLS, "sdlc-config", "references", "autonomy.md")
    if os.path.isfile(autonomy_path):
        text = read(autonomy_path)
        for gate in ("`manual_test`", "`land`", "`plan.approve`", "`decision`"):
            if gate not in text:
                error(autonomy_path, 0, "autonomy.md missing gate %s" % gate)
        for cat in ("`scope_change`", "`confirmed_decision`", "`security`", "`invariant`", "`data_loss`",
                    "`breaking_change`", "`close_without_work`", "`release`", "`foreign_work`",
                    "`rules_change`", "`no_clear_recommendation`"):
            if cat not in text:
                error(autonomy_path, 0, "autonomy.md missing critical category %s" % cat)
    for rel in (
        os.path.join("sdlc-config", "references", "integration-pr.md"),
        os.path.join("sdlc-ticket-kickoff", "references", "implement-and-close.md"),
        os.path.join("wild-frontend-designer", "references", "promotion-and-closeout.md"),
    ):
        p = os.path.join(SKILLS, rel)
        if os.path.isfile(p) and "never skipped by auto mode" in read(p).lower():
            error(p, 0, "obsolete unconditional ready/draft stop ('never skipped by auto mode')")


def check_auto_mode_question():
    """The mode is resolved in Step 0.5: ask once, keep it for the session (autonomy spec)."""
    rules = (
        (os.path.join("sdlc-config", "references", "step0.md"),
         ("Do we activate auto mode in this session?", "AUTO_MODE: ask", "whole session")),
        (os.path.join("sdlc-config", "references", "autonomy.md"), ("**whole session**", "CI=true")),
    )
    for rel, phrases in rules:
        p = os.path.join(SKILLS, rel)
        text = read(p) if os.path.isfile(p) else ""
        for phrase in phrases:
            if phrase not in text:
                error(p, 0, "auto mode rule missing: %r" % phrase)
    grill = os.path.join(SKILLS, "sdlc-grill", "SKILL.md")
    if os.path.isfile(grill) and "direct user invocation always asks" in read(grill):
        error(grill, 0, "sdlc-grill must accept auto mode in a direct call")
    epic = os.path.join(SKILLS, "sdlc-epic-delivery", "SKILL.md")
    if os.path.isfile(epic) and re.search(r'^\s*- "auto[- ]mode"', read(epic), re.M):
        error(epic, 0, "'auto-mode' is a mode signal, not a trigger of sdlc-epic-delivery")


def check_post_creation_handoff():
    create_skill = os.path.join(SKILLS, "sdlc-ticket-create", "SKILL.md")
    if os.path.isfile(create_skill) and "recommend `sdlc-ticket-audit`" in read(create_skill):
        error(create_skill, 0, "post-creation close-out must not recommend immediate sdlc-ticket-audit")
    templates = os.path.join(SKILLS, "sdlc-ticket-create", "references", "templates-and-reports.md")
    if os.path.isfile(templates):
        text = read(templates)
        if "audit it with `sdlc-ticket-audit`" in text or "audit decision coverage with `sdlc-ticket-audit`" in text:
            error(templates, 0, "post-creation template must not recommend immediate sdlc-ticket-audit")


def main(argv):
    global ROOT, SKILLS
    if len(argv) > 1:
        ROOT = os.path.abspath(argv[1])
        SKILLS = os.path.join(ROOT, "skills")
    names = skill_dirs()
    if not names:
        error(SKILLS, 0, "no skills found")
    triggers_seen = {}
    for name in names:
        check_skill(name, triggers_seen)
    scripts = script_files()
    mentioned = check_references(set(names), scripts)
    check_catalog(names)
    check_scripts(scripts, mentioned)
    check_part_lines(names)
    check_vision_files()
    check_diagram(names)
    check_decision_guard()
    check_step0(names)
    check_output_standard_and_decisions(names)
    check_gate_ids(names)
    check_autonomy_rules()
    check_auto_mode_question()
    check_post_creation_handoff()
    check_living_spec_guards()
    check_eval_scenarios(names)

    gha = bool(os.environ.get("GITHUB_ACTIONS"))
    for level, path, line, msg in sorted(problems, key=lambda p: (p[1], p[2], p[0])):
        if gha:
            kind = "error" if level == "ERROR" else "warning"
            print("::%s file=%s%s::%s" % (kind, path, ",line=%d" % line if line else "", msg))
        else:
            print("%s %s%s: %s" % (level, path, ":%d" % line if line else "", msg))
    failed = any(p[0] == "ERROR" for p in problems)
    total_lines = 0
    total_bytes = 0
    for name in names:
        p = os.path.join(SKILLS, name, "SKILL.md")
        if os.path.isfile(p):
            raw = read(p)
            total_lines += len(raw.splitlines())
            total_bytes += len(raw.encode("utf-8"))
    print("Checked %d skills (%d lines, %d bytes, ~%d tokens)" % (len(names), total_lines, total_bytes, total_bytes // 4))
    print("RESULT FAIL" if failed else "RESULT PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
