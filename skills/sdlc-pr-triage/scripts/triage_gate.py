#!/usr/bin/env python3
"""sdlc-pr-triage gate: prerequisites, verdict, report, verification, and actions. No model.

Usage (FOLDER is outside the repository: the session scratch folder, or a CI temp folder):
  triage_gate.py collect  --pr N --out FOLDER [--context FILE] [--review FILE] [--mode local|ci] [--set K=V ...]
      Layer 1 (prerequisites) + Layer 2 (triage_signals.py). Writes FOLDER/facts.json, FOLDER/draft.json,
      and FOLDER/judgment.template.json (the questions the model answers in FOLDER/judgment.json).
  triage_gate.py finalize --in FOLDER
      Adds the model's answers (they can only add reasons), writes FOLDER/triage.json and triage.md.
  triage_gate.py verify   --pr N --in FOLDER [--context FILE] [--review FILE] [--mode local|ci]
      Layer 4: checks triage.json again against fresh facts and a fresh run of Layers 1 and 2.
  triage_gate.py plan     --pr N --in FOLDER [--context FILE] [--review FILE] [--mode local|ci]
      verify, then write FOLDER/actions.json (host-neutral). A failed verify gives a HUMAN_REVIEW plan.
  triage_gate.py act      --pr N --in FOLDER [--context FILE] [--review FILE] [--mode local|ci] [--dry-run]
      plan, then run each action with the built-in adapter of repo.host (github, gitlab).
  triage_gate.py outputs  --in FOLDER
      key=value lines (verdict, head_sha, reasons, categories, report) for the CI system's outputs.
  triage_gate.py render   --in FOLDER
      write triage.md again from triage.json.

Exit codes: 0 = done (any verdict); 1 = verify rejected the result; 2 = internal error. Read the verdict
from triage.json or `outputs`, never from the exit code.
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import triage_signals as sig  # noqa: E402
import triage_hosts as hosts  # noqa: E402
from triage_signals import sdlc_config  # noqa: E402

VERDICTS = ("AUTO_MERGE", "HUMAN_REVIEW", "BLOCKED")
ANSWERS = ("YES", "NO", "UNSURE")
PREREQS = ("ci_green", "review_record", "review_verdict", "threads_resolved", "not_draft", "mergeable",
           "base_fresh", "no_stop_label", "openspec_archived")
REVIEW_MARKER = re.compile(r"<!--\s*sdlc:review:v1\s+(\{.*?\})\s*-->", re.DOTALL)
PR_CONTEXT_KEYS = ("head_sha", "base_sha")


class GateError(Exception):
    pass


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def read_json(path, default=None):
    if not path or not os.path.isfile(path):
        return default
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def write_json(path, data):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2)
        fh.write("\n")


def check_folder(root, folder, create=False):
    """FOLDER must be outside the repository, so no triage file is ever committed."""
    full = os.path.realpath(folder)
    rroot = os.path.realpath(root)
    if full == rroot or full.startswith(rroot + os.sep):
        raise GateError("the folder %s is inside the repository; use a scratch or temp folder outside it" % folder)
    if create:
        os.makedirs(full, exist_ok=True)
    elif not os.path.isdir(full):
        raise GateError("the folder %s does not exist" % folder)
    return full


# ------------------------------------------------------------------ inputs

def local_cfg(root):
    try:
        return sdlc_config.load(root)
    except Exception:  # noqa: BLE001 - facts can still come from --context
        return {}


def get_facts(root, pr, context):
    if context:
        f = read_json(context)
        if not isinstance(f, dict):
            raise GateError("%s is not a JSON object" % context)
    else:
        cfg = local_cfg(root)
        host = sdlc_config.get(cfg, "repo.host", "github")
        slug = sdlc_config.get(cfg, "repo.slug")
        if host not in hosts.SUPPORTED or not slug:
            raise GateError("repo.host %r has no built-in adapter (or repo.slug is missing): pass --context "
                            "pr-context.json (see references/triage-ci.md)" % host)
        try:
            f = hosts.facts(host, slug, pr)
        except hosts.HostError as exc:
            raise GateError(str(exc))
    for k in PR_CONTEXT_KEYS:
        if not f.get(k) or not re.fullmatch(r"[0-9a-f]{7,64}", str(f.get(k))):
            raise GateError("the PR facts have no valid %s" % k)
    if str(f.get("number", pr)) != str(pr):
        raise GateError("the PR facts are for PR %s, not %s" % (f.get("number"), pr))
    return f


def find_review(root, folder, review_file, facts, t):
    """The newest trusted review record: a file first, then a PR comment marker."""
    for path in (review_file, os.path.join(folder, "review.json") if folder else None):
        rec = read_json(path)
        if isinstance(rec, dict) and rec.get("head_sha"):
            rec["found_in"] = os.path.basename(path)
            return rec
    cfg = local_cfg(root)
    host, slug = sdlc_config.get(cfg, "repo.host", "github"), sdlc_config.get(cfg, "repo.slug")
    if host not in hosts.SUPPORTED or not slug:
        return None
    trusted = set(sig.sdlc_config.as_list(t.get("identities"))) | ({hosts.whoami(host)} - {None})
    try:
        bodies = hosts.comment_bodies(host, slug, facts.get("number"))
    except hosts.HostError:
        return None
    found = []
    for author, body in bodies:
        if author not in trusted:
            continue
        for m in REVIEW_MARKER.finditer(body or ""):
            try:
                rec = json.loads(m.group(1))
            except ValueError:
                continue
            if isinstance(rec, dict) and rec.get("head_sha"):
                rec["found_in"] = "PR comment by %s" % author
                found.append(rec)
    # Comments and review bodies come from two lists, so their order is not the order they were written.
    # A record for the current head wins; otherwise the newest record whose later commits are only the
    # archive commit; otherwise any record (it fails review_record with a clear reason).
    head = facts.get("head_sha", "")
    for rec in reversed(found):
        if head.startswith(str(rec["head_sha"])) or str(rec["head_sha"]).startswith(head):
            return rec
    cfg0 = local_cfg(root)
    root_dir = (sdlc_config.get(cfg0, "openspec.root", "openspec") or "openspec").strip("/")
    for rec in reversed(found):
        rhead = str(rec["head_sha"])
        if re.fullmatch(r"[0-9a-f]{7,64}", rhead) and is_ancestor(root, rhead, head):
            later = changed_between(root, rhead, head)
            if later and all(f.startswith(root_dir + "/") for f in later):
                return rec
    return found[-1] if found else None


def is_ancestor(root, a, b):
    return subprocess.run(["git", "merge-base", "--is-ancestor", a, b], cwd=root).returncode == 0


def changed_between(root, a, b):
    return [x for x in sig.git(root, "diff", "--name-only", "%s..%s" % (a, b)).split() if x]


# ------------------------------------------------------------------ layer 1

def prerequisites(root, facts, review, t, cfg):
    out = []

    def add(pid, result, details):
        out.append({"id": pid, "result": result, "details": details})

    head, base = facts["head_sha"], facts["base_sha"]
    ignore = set(sig.sdlc_config.as_list(t.get("ignore_checks"))) | {t.get("status_name")}
    checks = facts.get("checks")
    if checks is None:
        add("ci_green", "NOT_CHECKED", "the PR facts have no checks")
    else:
        req = [c for c in checks if c.get("required", True) and c.get("name") not in ignore]
        stale = [c["name"] for c in req if c.get("sha") and c["sha"] != head]
        bad = [c["name"] for c in req if c.get("state") not in ("SUCCESS", "SKIPPED")]
        if stale:
            add("ci_green", "FAIL", "checks ran on another commit: %s" % ", ".join(stale[:5]))
        elif bad:
            add("ci_green", "FAIL", "not passed yet: %s" % ", ".join("%s (%s)" % (c["name"], c.get("state"))
                                                                     for c in req if c["name"] in bad[:5]))
        else:
            add("ci_green", "PASS", "%d/%d required checks passed" % (len(req), len(req)))

    root_dir = (sdlc_config.get(cfg, "openspec.root", "openspec") or "openspec").strip("/")
    if not review:
        add("review_record", "FAIL", "no sdlc-pr-review record for head %s" % head[:7])
        add("review_verdict", "FAIL", "no review")
    else:
        rhead = str(review.get("head_sha"))
        fresh, how = False, ""
        if rhead == head:
            fresh, how = True, "same commit"
        elif re.fullmatch(r"[0-9a-f]{7,64}", rhead) and is_ancestor(root, rhead, head):
            later = changed_between(root, rhead, head)
            if later and all(f.startswith(root_dir + "/") for f in later):
                fresh, how = True, "later commits change only %s/ (archive)" % root_dir
        if fresh:
            add("review_record", "PASS", "review of %s (%s), %s" % (rhead[:7], how, review.get("found_in", "")))
        else:
            add("review_record", "FAIL", "the review is for %s, the PR head is %s" % (rhead[:7], head[:7]))
        verdict = str(review.get("verdict", "")).upper()
        ok = verdict == "APPROVED" or (verdict == "APPROVED WITH SUGGESTIONS" and t.get("allow_suggestions") is True)
        add("review_verdict", "PASS" if ok and fresh else "FAIL",
            "%s, %s blockers, round %s" % (verdict or "no verdict", review.get("blockers", "?"), review.get("round", "?")))

    u = facts.get("unresolved_threads")
    add("threads_resolved", "NOT_CHECKED" if u is None else ("PASS" if u == 0 else "FAIL"),
        "unknown" if u is None else "%d unresolved" % u)
    d = facts.get("draft")
    add("not_draft", "NOT_CHECKED" if d is None else ("FAIL" if d else "PASS"),
        "unknown" if d is None else ("draft" if d else "ready for review"))
    m = facts.get("mergeable")
    add("mergeable", "NOT_CHECKED" if m is None else ("PASS" if m else "FAIL"),
        "unknown" if m is None else ("merges cleanly" if m else "conflicts with the base branch"))
    if t.get("require_up_to_date"):
        fresh_base = is_ancestor(root, base, head)
        add("base_fresh", "PASS" if fresh_base else "FAIL",
            "contains the base branch" if fresh_base else "behind the base branch: update it")
    else:
        add("base_fresh", "PASS", "not required (triage.require_up_to_date is false)")
    labels = facts.get("labels")
    stop = sorted(set(labels or []) & set(sig.sdlc_config.as_list(t.get("stop_labels"))))
    add("no_stop_label", "NOT_CHECKED" if labels is None else ("FAIL" if stop else "PASS"),
        "unknown" if labels is None else ("stop label: %s" % ", ".join(stop) if stop else "no stop label"))
    if sdlc_config.get(cfg, "openspec.enabled", True):
        touched = {f.split("/")[2] for f in sig.git(root, "diff", "--name-only", "%s...%s" % (base, head)).split()
                   if f.startswith(root_dir + "/changes/") and f.count("/") >= 3 and f.split("/")[2] != "archive"}
        active = sorted(c for c in touched
                        if subprocess.run(["git", "cat-file", "-e", "%s:%s/changes/%s" % (head, root_dir, c)],
                                          cwd=root, capture_output=True).returncode == 0)
        add("openspec_archived", "FAIL" if active else "PASS",
            "archive the OpenSpec change first: %s" % ", ".join(active) if active else "no active change in this PR")
    else:
        add("openspec_archived", "PASS", "OpenSpec is off")
    return out


def provenance(facts, t):
    reasons = []

    def add(rule, what, check):
        reasons.append({"category": "provenance", "source": "signal", "rule": rule, "location": "",
                        "files": [], "what": what, "check": check})

    if facts.get("from_fork") is None:
        add("fork_unknown", "The PR facts do not say whether the PR comes from a fork.",
            "Confirm where the PR comes from.")
    elif facts.get("from_fork"):
        add("fork", "The PR comes from a fork.", "Review outside code yourself; triage never merges a fork.")
    trusted = sig.sdlc_config.as_list(t.get("trusted_authors"))
    if trusted and facts.get("author") not in trusted:
        add("untrusted_author", "The author `%s` is not in `triage.trusted_authors`." % facts.get("author"),
            "Review the change: the author is not on the trusted list.")
    return reasons


def not_checked_reasons(prereqs):
    return [{"category": "not_checked", "source": "signal", "rule": "prerequisite:%s" % p["id"], "location": "",
             "files": [], "what": "The prerequisite `%s` could not be checked: %s." % (p["id"], p["details"]),
             "check": "Check `%s` by hand." % p["id"]} for p in prereqs if p["result"] == "NOT_CHECKED"]


def decide(prereqs, reasons):
    if any(p["result"] == "FAIL" for p in prereqs):
        return "BLOCKED"
    return "HUMAN_REVIEW" if reasons else "AUTO_MERGE"


def run_layers(root, pr, facts, review, mode, overrides, branch=None):
    """Layers 1 and 2 from scratch. Returns (settings, cfg, source, records, prereqs, reasons, stats)."""
    cfg, source = sig.config_at(root, facts["base_sha"])
    t = sig.effective_settings(cfg)
    records = sig.apply_overrides(t, overrides, mode)
    prereqs = prerequisites(root, facts, review, t, cfg)
    reasons, stats = sig.compute(root, facts["base_sha"], facts["head_sha"], t, cfg,
                                 branch or facts.get("branch"))
    reasons = reasons + provenance(facts, t) + not_checked_reasons(prereqs)
    for r, rec in zip(records, overrides or []):
        r["text"] = rec
    return t, cfg, source, records, prereqs, reasons, stats


def ticket_id(cfg, title, branch):
    prefix = sdlc_config.get(cfg, "tracker.key_prefix")
    for text in (title or "", branch or ""):
        if prefix:
            m = re.search(r"\b%s-\d+\b" % re.escape(prefix), text, re.IGNORECASE)
            if m:
                return m.group(0).upper()
    return None


# ------------------------------------------------------------------ collect / finalize

def cmd_collect(args, root):
    folder = check_folder(root, args.out, create=True)
    facts = get_facts(root, args.pr, args.context)
    cfg0, _ = sig.config_at(root, facts["base_sha"])
    review = find_review(root, folder, args.review, facts, sig.effective_settings(cfg0))
    t, cfg, source, records, prereqs, reasons, stats = run_layers(root, args.pr, facts, review, args.mode, args.set)
    write_json(os.path.join(folder, "facts.json"), facts)
    if review:
        write_json(os.path.join(folder, "review.used.json"), review)
    draft = {
        "schema": "triage/v1", "verdict": None, "shadow": not t.get("auto_merge"),
        "pr": {"number": facts.get("number"), "url": facts.get("url"), "title": facts.get("title")},
        "head_sha": facts["head_sha"], "base_sha": facts["base_sha"],
        "ticket": ticket_id(cfg, facts.get("title"), facts.get("branch")), "mode": args.mode,
        "created_at": now(), "config_source": source, "prerequisites": prereqs, "reasons": reasons,
        "judgment": [], "reviewers": [], "overrides": records, "stats": stats,
        "pre_verdict": decide(prereqs, reasons),
    }
    write_json(os.path.join(folder, "draft.json"), draft)
    template = {"answers": [{"category": c, "answer": "YES | NO | UNSURE", "location": "path:line or empty",
                             "what": "the observed fact", "check": "what a human must check (YES/UNSURE)",
                             "evidence": "why NO is true, or why YES/UNSURE"} for c in sig.JUDGMENT_CATEGORIES],
                "business_rules": sig.sdlc_config.as_list(t.get("business_rules")),
                "critical_areas": sig.sdlc_config.as_list(sdlc_config.get(cfg, "review.critical_areas"))}
    write_json(os.path.join(folder, "judgment.template.json"), template)
    fails = [p["id"] for p in prereqs if p["result"] == "FAIL"]
    print("PRE_VERDICT %s" % draft["pre_verdict"])
    print("PREREQUISITES %s" % (", ".join("%s FAIL" % f for f in fails) or "all PASS or NOT_CHECKED"))
    print("SIGNALS %d (%s)" % (len(reasons), ", ".join(sorted({r["category"] for r in reasons})) or "none"))
    for r in records:
        print("OVERRIDE %s %s %s — %s" % (r["key"], r["op"], r["to"],
                                          "applied (%s)" % r["direction"] if r["applied"] else "refused: " + r["refused_because"]))
    print("NEXT write %s/judgment.json (see judgment.template.json), then: triage_gate.py finalize --in %s"
          % (folder, folder))
    return 0


def judgment_reasons(judgment):
    """Turn the model's answers into reasons. Missing or invalid answers become UNSURE."""
    answers = {}
    for a in (judgment or {}).get("answers") or []:
        if isinstance(a, dict) and a.get("category") in sig.JUDGMENT_CATEGORIES:
            answers[a["category"]] = a
    rows, reasons = [], []
    for cat in sig.JUDGMENT_CATEGORIES:
        a = answers.get(cat) or {}
        ans = str(a.get("answer", "")).upper()
        if ans not in ANSWERS:
            ans, a = "UNSURE", {"what": "The model gave no valid answer for this category.",
                                "check": "Check this category by hand."}
        rows.append({"category": cat, "answer": ans, "evidence": str(a.get("evidence", ""))[:500]})
        if ans != "NO":
            reasons.append({"category": cat, "source": "model", "answer": ans, "rule": "judgment",
                            "location": str(a.get("location") or ""), "files": [],
                            "what": str(a.get("what") or "The model answered %s." % ans)[:500],
                            "check": str(a.get("check") or "Check this category by hand.")[:500]})
    return rows, reasons


def reviewers_for(root, reasons, t, base):
    out = []
    by_cat = t.get("reviewers") or {}
    for r in reasons:
        for rv in sig.sdlc_config.as_list(by_cat.get(r["category"])):
            if rv not in out:
                out.append(rv)
    owners_text = None
    for rel in ("CODEOWNERS", ".github/CODEOWNERS", "docs/CODEOWNERS", ".gitlab/CODEOWNERS"):
        owners_text = sig.show(root, base, rel)
        if owners_text:
            break
    if owners_text:
        rules = []
        for line in owners_text.splitlines():
            parts = line.split("#", 1)[0].split()
            if len(parts) >= 2 and not parts[0].startswith("["):
                rules.append((parts[0], parts[1:]))
        for r in reasons:
            for f in r.get("files") or []:
                owners = []
                for pat, who in rules:  # last match wins, as on GitHub and GitLab
                    p = pat.lstrip("/")
                    if p.endswith("/") and (f.startswith(p) or "/" + p in "/" + f):
                        owners = who
                    elif re.fullmatch(re.escape(p).replace(r"\*", "[^/]*"), f) or f.startswith(p.rstrip("*") + "/"):
                        owners = who
                    elif pat == "*":
                        owners = who
                for o in owners:
                    if o not in out:
                        out.append(o)
    return out


def cmd_finalize(args, root):
    folder = check_folder(root, args.in_)
    draft = read_json(os.path.join(folder, "draft.json"))
    if not isinstance(draft, dict):
        raise GateError("no draft.json in %s: run collect first" % folder)
    judgment = read_json(os.path.join(folder, "judgment.json"), {})
    rows, model_reasons = judgment_reasons(judgment)
    tri = dict(draft)
    tri.pop("pre_verdict", None)
    tri["judgment"] = rows
    tri["reasons"] = draft["reasons"] + model_reasons  # the model only adds
    tri["verdict"] = decide(tri["prerequisites"], tri["reasons"])
    cfg, _ = sig.config_at(root, tri["base_sha"])
    t = sig.effective_settings(cfg)
    tri["reviewers"] = reviewers_for(root, tri["reasons"], t, tri["base_sha"]) if tri["verdict"] == "HUMAN_REVIEW" else []
    tri["tool"] = {"skill": "sdlc-pr-triage", "model": str((judgment or {}).get("model") or "")}
    problems = schema_problems(tri)
    if problems:
        raise GateError("triage.json would be invalid: " + "; ".join(problems))
    write_json(os.path.join(folder, "triage.json"), tri)
    with open(os.path.join(folder, "triage.md"), "w", encoding="utf-8") as fh:
        fh.write(render(tri))
    print("VERDICT %s%s" % (tri["verdict"], " (shadow mode: report only)" if tri.get("shadow") and tri["verdict"] == "AUTO_MERGE" else ""))
    print("REPORT %s" % os.path.join(folder, "triage.md"))
    return 0


# ------------------------------------------------------------------ schema / verify

def schema_problems(tri):
    p = []
    if not isinstance(tri, dict):
        return ["not a JSON object"]
    if tri.get("schema") != "triage/v1":
        p.append("schema is not triage/v1")
    if tri.get("verdict") not in VERDICTS:
        p.append("verdict is not one of %s" % ", ".join(VERDICTS))
    for k in ("head_sha", "base_sha"):
        if not re.fullmatch(r"[0-9a-f]{7,64}", str(tri.get(k, ""))):
            p.append("%s is not a commit id" % k)
    for k in ("prerequisites", "reasons", "judgment", "overrides"):
        if not isinstance(tri.get(k), list):
            p.append("%s is not a list" % k)
    if p:
        return p
    for pre in tri["prerequisites"]:
        if not isinstance(pre, dict) or pre.get("result") not in ("PASS", "FAIL", "NOT_CHECKED"):
            p.append("a prerequisite has no valid result")
    for r in tri["reasons"]:
        if not isinstance(r, dict) or not all(isinstance(r.get(k), str) for k in ("category", "what", "check")):
            p.append("a reason misses category, what, or check")
    if (tri["verdict"] == "AUTO_MERGE") != (not tri["reasons"] and all(
            x.get("result") == "PASS" for x in tri["prerequisites"])):
        p.append("the verdict does not match the prerequisites and reasons")
    if tri["verdict"] == "BLOCKED" and not any(x.get("result") == "FAIL" for x in tri["prerequisites"]):
        p.append("BLOCKED without a failed prerequisite")
    if tri["verdict"] == "AUTO_MERGE":
        cats = {j.get("category"): j.get("answer") for j in tri["judgment"] if isinstance(j, dict)}
        if any(cats.get(c) != "NO" for c in sig.JUDGMENT_CATEGORIES):
            p.append("AUTO_MERGE without a NO answer for every category")
    return p


def verify(root, folder, pr, context, review_file, mode):
    """Layer 4. Returns (triage, facts, settings, problems)."""
    tri = read_json(os.path.join(folder, "triage.json"))
    problems = schema_problems(tri) if tri is not None else ["no triage.json"]
    if problems:
        return tri, None, None, problems
    facts = get_facts(root, pr, context)
    if facts["head_sha"] != tri["head_sha"]:
        problems.append("the PR head is %s, the triage is for %s" % (facts["head_sha"][:7], tri["head_sha"][:7]))
    if facts["base_sha"] != tri["base_sha"]:
        problems.append("the PR base is %s, the triage used %s" % (facts["base_sha"][:7], tri["base_sha"][:7]))
    trusted_overrides = []
    for r in tri.get("overrides") or []:
        if r.get("applied") and r.get("text") and (mode == "local" or r.get("direction") == "tighten"):
            trusted_overrides.append(r["text"])
    cfg0, _ = sig.config_at(root, facts["base_sha"])
    review = find_review(root, folder, review_file, facts, sig.effective_settings(cfg0))
    t, cfg, _, _, prereqs, reasons, _ = run_layers(root, pr, facts, review, mode, trusted_overrides)
    file_pre = {x["id"]: x["result"] for x in tri["prerequisites"]}
    for x in prereqs:
        if x["result"] != "PASS" and file_pre.get(x["id"]) == "PASS":
            problems.append("prerequisite %s is %s now, the triage says PASS" % (x["id"], x["result"]))
    keys = {(r["category"], r.get("rule")) for r in tri["reasons"]}
    for r in reasons:
        if (r["category"], r.get("rule")) not in keys:
            problems.append("signal %s/%s is missing from the triage" % (r["category"], r.get("rule")))
    if mode == "ci" and tri.get("verdict") == "AUTO_MERGE" and not t.get("auto_merge") and not tri.get("shadow"):
        problems.append("auto_merge is false in the config, but the triage is not in shadow mode")
    return tri, facts, t, problems


def write_verify(folder, tri, problems):
    write_json(os.path.join(folder, "verify.json"),
               {"verified": not problems, "head_sha": (tri or {}).get("head_sha"), "problems": problems, "at": now()})


def cmd_verify(args, root):
    folder = check_folder(root, args.in_)
    tri, _, _, problems = verify(root, folder, args.pr, args.context, args.review, args.mode)
    write_verify(folder, tri, problems)
    for p in problems:
        print("PROBLEM %s" % p)
    print("RESULT %s" % ("VERIFIED" if not problems else "REJECTED"))
    return 0 if not problems else 1


# ------------------------------------------------------------------ plan / act

def fallback_report(tri, problems):
    head = (tri or {}).get("head_sha") or "unknown"
    lines = [
        "# PR Triage: HUMAN_REVIEW (verification failed)", "",
        "> **TL;DR** — NEEDS YOUR DECISION: the triage result failed its own check, so a human must review. "
        "**You need to:** review the whole PR.", "",
        "| Field | Value |", "| :--- | :--- |", "| **Head** | `%s` |" % str(head)[:12], "",
        "## What failed", "",
    ] + ["%d. %s" % (i + 1, p) for i, p in enumerate(problems or ["no triage.json"])] + [
        ""] + decisions_section([("Verdict HUMAN_REVIEW: the triage result failed its own check", "`triage.md`")]) + [
        "", '<!-- sdlc:triage:v1 {"verdict":"HUMAN_REVIEW","head_sha":"%s","verified":false} -->' % head, "",
        "**Next step:** a reviewer reviews the whole PR; run the triage again after the next push.", ""]
    return "\n".join(lines)


def make_plan(root, folder, tri, facts, t, problems, cfg):
    labels = t.get("labels") or sig.DEFAULTS["labels"]
    all_labels = [labels.get("human"), labels.get("blocked"), labels.get("auto")]
    shadow = not t.get("auto_merge")
    head = (facts or {}).get("head_sha") or (tri or {}).get("head_sha")
    report = os.path.join(folder, "triage.md")
    verdict = tri["verdict"] if not problems else "HUMAN_REVIEW"
    if problems:
        report = os.path.join(folder, "triage.fallback.md")
        with open(report, "w", encoding="utf-8") as fh:
            fh.write(fallback_report(tri, problems))
    plan = {"schema": "triage-actions/v1", "verdict": verdict, "verified": not problems, "shadow": shadow,
            "head_sha": head, "comment_file": report, "labels_add": [], "labels_remove": [], "reviewers": [],
            "status": None, "approve": False, "merge": None, "problems": problems}

    def status(state, desc):
        if not shadow and head:
            plan["status"] = {"sha": head, "name": t.get("status_name") or "sdlc/triage", "state": state,
                              "description": desc}

    def set_label(name):
        plan["labels_add"] = [name] if name else []
        plan["labels_remove"] = [x for x in all_labels if x and x != name and x in ((facts or {}).get("labels") or [])]

    if verdict == "AUTO_MERGE":
        if shadow:
            plan["note"] = "shadow mode: report only, no label, status, approval, or merge"
        else:
            set_label(labels.get("auto"))
            status("success", "AUTO_MERGE: no point needs a human")
            plan["approve"] = bool(t.get("approve", True))
            plan["merge"] = {"sha": head, "method": sdlc_config.get(cfg, "repo.merge_method", "squash"),
                             "when_checks_pass": bool(t.get("merge_when_checks_pass", True)),
                             "delete_branch": bool(sdlc_config.get(cfg, "repo.delete_branch_on_merge", True))}
    elif verdict == "HUMAN_REVIEW":
        humans = [a for a in (facts or {}).get("approvals") or []
                  if a != (facts or {}).get("author") and a not in sig.sdlc_config.as_list(t.get("identities"))]
        if humans and not problems:
            set_label(None)
            status("success", "human review done by %s" % ", ".join(humans[:3]))
            plan["note"] = "a human approved the head commit; the host's rules decide the merge"
        else:
            set_label(labels.get("human"))
            plan["reviewers"] = list((tri or {}).get("reviewers") or [])
            cats = sorted({r["category"] for r in (tri or {}).get("reasons") or []})
            status("pending", "human review needed: %s" % (", ".join(cats) or "triage check failed"))
    else:
        set_label(labels.get("blocked"))
        fails = [p["id"] for p in tri["prerequisites"] if p["result"] == "FAIL"]
        status("failure", "BLOCKED: %s" % ", ".join(fails))
    if facts and facts.get("from_fork"):
        plan["merge"], plan["approve"] = None, False
    return plan


def cmd_plan(args, root, quiet=False):
    folder = check_folder(root, args.in_)
    try:
        tri, facts, t, problems = verify(root, folder, args.pr, args.context, args.review, args.mode)
    except (GateError, sig.TriageError) as exc:
        tri, facts, t, problems = read_json(os.path.join(folder, "triage.json")), None, None, [str(exc)]
    write_verify(folder, tri if isinstance(tri, dict) else None, problems)
    if t is None:
        cfg = {}
        try:
            base = (facts or tri or {}).get("base_sha")
            cfg = sig.config_at(root, base)[0] if base else local_cfg(root)
        except Exception:  # noqa: BLE001
            cfg = local_cfg(root)
        t = sig.effective_settings(cfg)
    else:
        cfg = sig.config_at(root, facts["base_sha"])[0]
    if not isinstance(tri, dict) or problems:
        tri = tri if isinstance(tri, dict) else {"verdict": "HUMAN_REVIEW", "prerequisites": [], "reasons": []}
    plan = make_plan(root, folder, tri, facts, t, problems, cfg)
    write_json(os.path.join(folder, "actions.json"), plan)
    if not quiet:
        print("PLAN %s%s → %s" % (plan["verdict"], "" if plan["verified"] else " (verification failed)",
                                  os.path.join(folder, "actions.json")))
    return plan, cfg


def cmd_act(args, root):
    plan, cfg = cmd_plan(args, root, quiet=True)
    host, slug = sdlc_config.get(cfg, "repo.host", "github"), sdlc_config.get(cfg, "repo.slug")
    if host not in hosts.SUPPORTED:
        print("PLAN %s → %s" % (plan["verdict"], os.path.join(args.in_, "actions.json")))
        print("NO_ADAPTER repo.host %r: run actions.json with your CI step (references/triage-ci.md)" % host)
        return 0
    cmds = hosts.action_commands(host, slug, args.pr, plan, {})
    if args.dry_run:
        for step, argv in cmds:
            print("DRY_RUN %-17s %s" % (step, " ".join(argv)))
        print("VERDICT %s" % plan["verdict"])
        return 0
    results = hosts.execute(cmds)
    write_json(os.path.join(args.in_, "act.json"), {"plan": plan, "results": results, "at": now()})
    for r in results:
        print("%-4s %-17s %s" % ("OK" if r["ok"] else "FAIL", r["step"], r["detail"]))
    print("VERDICT %s" % plan["verdict"])
    return 0 if all(r["ok"] or r["step"] in hosts.NON_BLOCKING for r in results) else 2


def cmd_outputs(args, root):
    folder = check_folder(root, args.in_)
    tri = read_json(os.path.join(folder, "triage.json")) or {}
    ver = read_json(os.path.join(folder, "verify.json")) or {}
    raw = tri.get("verdict") if tri.get("verdict") in VERDICTS and not schema_problems(tri) else "HUMAN_REVIEW"
    verified = ver.get("verified") is True and ver.get("head_sha") == tri.get("head_sha")
    # Without a passed Layer 4 check for this same head, AUTO_MERGE is never reported: a step that
    # merges on `verdict` alone must not skip the consistency check.
    verdict = raw if verified or raw != "AUTO_MERGE" else "HUMAN_REVIEW"
    print("verdict=%s" % verdict)
    print("triage_verdict=%s" % raw)
    print("head_sha=%s" % tri.get("head_sha", ""))
    print("shadow=%s" % str(bool(tri.get("shadow", True))).lower())
    print("reasons=%d" % len(tri.get("reasons") or []))
    print("categories=%s" % ",".join(sorted({r.get("category", "") for r in tri.get("reasons") or []})))
    print("verified=%s" % str(verified).lower())
    print("report=%s" % os.path.join(folder, "triage.md"))
    return 0


# ------------------------------------------------------------------ render

def decisions_section(rows):
    """The report's '## Decisions' section (output standard, section 2). rows: (decision, where);
    the triage runs without the user, so every row is made by the Agent."""
    cell = lambda s: str(s).replace("|", "\\|").replace("\n", " ")  # noqa: E731
    out = ["## Decisions", ""]
    if not rows:
        return out + ["N/A — no decisions"]
    out += ["| Decision | Made by | Where |", "| :--- | :--- | :--- |"]
    return out + ["| %s | Agent | %s |" % (cell(d), cell(w)) for d, w in rows]


def render(tri):
    v = tri["verdict"]
    shadow = tri.get("shadow")
    title = (tri.get("pr") or {}).get("title") or "PR %s" % (tri.get("pr") or {}).get("number")
    ticket = "[%s] " % tri["ticket"] if tri.get("ticket") else ""
    reasons = tri.get("reasons") or []
    cats = sorted({r["category"] for r in reasons})
    fails = [p for p in tri["prerequisites"] if p["result"] == "FAIL"]
    if v == "AUTO_MERGE":
        tldr = ("DONE: AUTO_MERGE — no point needs a human%s." % (
            "; shadow mode, so nothing is merged" if shadow else "; the PR merges without a human review"))
        need = "nothing"
    elif v == "HUMAN_REVIEW":
        tldr = "NEEDS YOUR DECISION: %d point(s) need a human: %s." % (len(reasons), ", ".join(cats))
        need = "check the %d point(s) below, then approve or request changes" % len(reasons)
    else:
        tldr = "BLOCKED: %d prerequisite(s) failed: %s." % (len(fails), ", ".join(p["id"] for p in fails))
        need = "fix the failed prerequisites, then push"
    pre = " · ".join("%s %s" % (p["id"], {"PASS": "✅", "FAIL": "❌"}.get(p["result"], "❓"))
                     for p in tri["prerequisites"])
    st = tri.get("stats") or {}
    ov = [o for o in tri.get("overrides") or []]
    ov_text = "; ".join("`%s` %s %s (%s)" % (o["key"], o["op"], o.get("to"),
                                             "applied" if o.get("applied") else "refused: " + o.get("refused_because", ""))
                        for o in ov) or "none"
    pr = tri.get("pr") or {}
    lines = [
        "# PR Triage: %s%s — %s%s" % (ticket, title, v, " (shadow)" if shadow and v == "AUTO_MERGE" else ""), "",
        "> **TL;DR** — %s **You need to:** %s." % (tldr, need), "",
        "| Field | Value |", "| :--- | :--- |",
        "| **PR** | %s · head `%s` |" % ("[#%s](%s)" % (pr.get("number"), pr["url"]) if pr.get("url")
                                         else "#%s" % pr.get("number"), tri["head_sha"][:7]),
        "| **Prerequisites** | %s |" % pre,
        "| **Size** | %s files, +%s/-%s |" % (st.get("files", "?"), st.get("lines_added", "?"), st.get("lines_removed", "?")),
        "| **Reviewers** | %s |" % (", ".join(tri.get("reviewers") or []) or "N/A"),
        "| **Overrides** | %s |" % ov_text,
        "| **Mode** | %s%s |" % (tri.get("mode"), ", shadow (auto merge is off)" if shadow else ""), "",
    ]
    if fails:
        lines += ["## What to fix first (%d)" % len(fails), ""]
        lines += ["%d. **%s** — %s" % (i + 1, p["id"], p["details"]) for i, p in enumerate(fails)] + [""]
    lines += ["## What a human must check (%d)" % len(reasons), ""]
    if not reasons:
        lines += ["N/A — no signal fired and the model answered NO for every category.", ""]
    for i, r in enumerate(reasons):
        loc = " — `%s`" % r["location"] if r.get("location") else ""
        src = "model, %s" % r.get("answer") if r.get("source") == "model" else "signal %s" % r.get("rule")
        lines += ["%d. **[%s]** %s%s" % (i + 1, r["category"], r["what"], loc),
                  "   - **Check:** %s" % r["check"], "   - **Source:** %s" % src]
    lines += ["", "## Model answers", "", "| Category | Answer |", "| :--- | :--- |"]
    lines += ["| %s | %s |" % (j["category"], j["answer"]) for j in tri.get("judgment") or []] or ["| N/A | N/A |"]
    rows = [("Verdict %s%s" % (v, " (shadow mode, nothing merges)" if shadow and v == "AUTO_MERGE" else ""),
             "`triage.json` verdict")]
    rows += [("%s: model answered %s, so a human checks it" % (j["category"], j["answer"]), "`triage.json` judgment")
             for j in tri.get("judgment") or [] if j.get("answer") in ("YES", "UNSURE")]
    rows += [("Override `%s` %s %s: %s" % (o["key"], o["op"], o.get("to"),
                                           "applied" if o.get("applied") else "refused, " + o.get("refused_because", "")),
              "`triage.json` overrides") for o in ov]
    lines += [""] + decisions_section(rows)
    marker = json.dumps({"verdict": v, "head_sha": tri["head_sha"], "shadow": bool(shadow)}, separators=(",", ":"))
    nxt = {"AUTO_MERGE": "nothing; the PR merges when the host's checks pass." if not shadow
           else "a human reviews as usual; compare their result with this triage.",
           "HUMAN_REVIEW": "a reviewer checks the points above and approves or requests changes.",
           "BLOCKED": "fix the failed prerequisites and push; the triage runs again."}[v]
    lines += ["", "<!-- sdlc:triage:v1 %s -->" % marker, "", "**Next step:** %s" % nxt, ""]
    return "\n".join(lines)


def cmd_render(args, root):
    folder = check_folder(root, args.in_)
    tri = read_json(os.path.join(folder, "triage.json"))
    problems = schema_problems(tri) if tri is not None else ["no triage.json"]
    if problems:
        raise GateError("; ".join(problems))
    with open(os.path.join(folder, "triage.md"), "w", encoding="utf-8") as fh:
        fh.write(render(tri))
    print("REPORT %s" % os.path.join(folder, "triage.md"))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("collect", "finalize", "verify", "plan", "act", "outputs", "render"):
        p = sub.add_parser(name)
        if name == "collect":
            p.add_argument("--out", required=True)
        else:
            p.add_argument("--in", dest="in_", required=True)
        if name in ("collect", "verify", "plan", "act"):
            p.add_argument("--pr", required=True)
            p.add_argument("--context")
            p.add_argument("--review")
            p.add_argument("--mode", choices=["local", "ci"],
                           default="ci" if os.environ.get("CI", "").lower() in ("1", "true", "yes") else "local")
        if name == "collect":
            p.add_argument("--set", action="append", default=[])
        if name == "act":
            p.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)
    root = sdlc_config.repo_root()
    try:
        return {"collect": cmd_collect, "finalize": cmd_finalize, "verify": cmd_verify,
                "plan": lambda a, r: (cmd_plan(a, r), 0)[1], "act": cmd_act, "outputs": cmd_outputs,
                "render": cmd_render}[args.cmd](args, root)
    except (GateError, sig.TriageError, ValueError, RuntimeError) as exc:
        print("ERROR %s" % exc)
        return 2


if __name__ == "__main__":
    sys.exit(main())
