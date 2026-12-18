#!/usr/bin/env python3
"""Built-in code host adapters for sdlc-pr-triage: GitHub (gh) and GitLab (glab).

Imported by triage_gate.py. Three jobs:
  facts(host, slug, pr)              read the PR facts as a pr-context dict (schema pr-context/v1)
  comment_bodies(host, slug, pr)     [(author, body)] of PR comments and reviews, to find sdlc markers
  action_commands(host, slug, pr, actions, settings)   the CLI commands for an actions.json plan

Other hosts (repo.host: other) have no adapter: the CI stage writes pr-context.json from the host API
and runs actions.json itself (see references/triage-ci.md).

Run directly for a read-only check: triage_hosts.py facts <github|gitlab> <owner/name> <pr>
"""
import json
import shutil
import subprocess
import sys
from urllib.parse import quote

SUPPORTED = ("github", "gitlab")
MERGE_FLAGS = {"squash": "--squash", "merge": "--merge", "rebase": "--rebase"}


class HostError(Exception):
    pass


def _run(argv, timeout=60):
    if not shutil.which(argv[0]):
        raise HostError("%s is not installed" % argv[0])
    try:
        out = subprocess.run(argv, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise HostError("%s timed out" % " ".join(argv[:3]))
    return out.returncode, out.stdout, out.stderr


def _json(argv, ok_codes=(0,)):
    code, out, err = _run(argv)
    if code not in ok_codes and not out.strip():
        raise HostError("%s failed: %s" % (" ".join(argv[:3]), (err or out).strip()[:200]))
    try:
        return json.loads(out or "null")
    except ValueError:
        raise HostError("%s did not return JSON" % " ".join(argv[:3]))


def whoami(host):
    try:
        if host == "github":
            return (_json(["gh", "api", "user"]) or {}).get("login")
        if host == "gitlab":
            return (_json(["glab", "api", "user"]) or {}).get("username")
    except HostError:
        return None
    return None


# ------------------------------------------------------------------ facts

def _github_facts(slug, pr):
    owner, name = slug.split("/", 1)
    v = _json(["gh", "pr", "view", str(pr), "--repo", slug, "--json",
               "number,url,headRefOid,baseRefOid,headRefName,title,author,isCrossRepository,isDraft,"
               "mergeable,labels,reviews"])
    # gh pr checks exits 1 (failed) or 8 (pending) but still prints the JSON.
    checks = _json(["gh", "pr", "checks", str(pr), "--repo", slug, "--required", "--json", "name,state,bucket"],
                   ok_codes=(0, 1, 8)) or []
    q = ("query($o:String!,$n:String!,$p:Int!){repository(owner:$o,name:$n){pullRequest(number:$p)"
         "{reviewThreads(first:100){totalCount nodes{isResolved}}}}}")
    threads = _json(["gh", "api", "graphql", "-f", "query=" + q, "-f", "o=" + owner, "-f", "n=" + name,
                     "-F", "p=%d" % int(pr)])
    nodes = (((threads or {}).get("data") or {}).get("repository") or {}).get("pullRequest") or {}
    nodes = (nodes.get("reviewThreads") or {})
    unresolved = None
    if nodes.get("totalCount", 0) <= 100:
        unresolved = sum(1 for n in nodes.get("nodes") or [] if not n.get("isResolved"))
    head = v.get("headRefOid")
    approvals = sorted({(r.get("author") or {}).get("login") for r in v.get("reviews") or []
                        if r.get("state") == "APPROVED" and (r.get("commit") or {}).get("oid", head) == head})
    state_map = {"pass": "SUCCESS", "fail": "FAILURE", "pending": "PENDING", "skipping": "SKIPPED", "cancel": "FAILURE"}
    mergeable = {"MERGEABLE": True, "CONFLICTING": False}.get(v.get("mergeable"))
    return {
        "schema": "pr-context/v1", "host": "github", "number": v.get("number"), "url": v.get("url"),
        "title": v.get("title"), "branch": v.get("headRefName"), "head_sha": head, "base_sha": v.get("baseRefOid"),
        "author": (v.get("author") or {}).get("login"), "from_fork": bool(v.get("isCrossRepository")),
        "draft": bool(v.get("isDraft")), "mergeable": mergeable,
        "labels": [lb.get("name") for lb in v.get("labels") or []],
        "unresolved_threads": unresolved, "approvals": [a for a in approvals if a],
        "checks": [{"name": c.get("name"), "required": True, "sha": head,
                    "state": state_map.get(c.get("bucket"), "PENDING")} for c in checks],
    }


def _gitlab_facts(slug, pr):
    pid = quote(slug, safe="")
    mr = _json(["glab", "api", "projects/%s/merge_requests/%s" % (pid, pr)])
    appr = _json(["glab", "api", "projects/%s/merge_requests/%s/approvals" % (pid, pr)]) or {}
    head = mr.get("sha")
    pipe = mr.get("head_pipeline") or {}
    pstate = {"success": "SUCCESS", "failed": "FAILURE", "canceled": "FAILURE", "skipped": "SKIPPED"}.get(
        pipe.get("status"), "PENDING")
    merge_status = mr.get("detailed_merge_status") or mr.get("merge_status")
    mergeable = False if mr.get("has_conflicts") else (True if merge_status in ("mergeable", "can_be_merged") else None)
    resolved = mr.get("blocking_discussions_resolved")
    return {
        "schema": "pr-context/v1", "host": "gitlab", "number": mr.get("iid"), "url": mr.get("web_url"),
        "title": mr.get("title"), "branch": mr.get("source_branch"), "head_sha": head,
        "base_sha": (mr.get("diff_refs") or {}).get("base_sha"),
        "author": (mr.get("author") or {}).get("username"),
        "from_fork": mr.get("source_project_id") != mr.get("target_project_id"),
        "draft": bool(mr.get("draft") or mr.get("work_in_progress")), "mergeable": mergeable,
        "labels": list(mr.get("labels") or []),
        "unresolved_threads": None if resolved is None else (0 if resolved else 1),
        "approvals": sorted({(a.get("user") or {}).get("username") for a in appr.get("approved_by") or []} - {None}),
        "checks": ([{"name": "pipeline", "required": True, "sha": pipe.get("sha") or head, "state": pstate}]
                   if pipe else []),
    }


def facts(host, slug, pr):
    if host == "github":
        return _github_facts(slug, pr)
    if host == "gitlab":
        return _gitlab_facts(slug, pr)
    raise HostError("no built-in adapter for repo.host %r: pass --context pr-context.json" % host)


def comment_bodies(host, slug, pr):
    """[(author, body)] of PR comments and review bodies, oldest first."""
    out = []
    if host == "github":
        for path in ("repos/%s/issues/%s/comments" % (slug, pr), "repos/%s/pulls/%s/reviews" % (slug, pr)):
            for c in _json(["gh", "api", "--paginate", path]) or []:
                out.append(((c.get("user") or {}).get("login"), c.get("body") or ""))
    elif host == "gitlab":
        pid = quote(slug, safe="")
        for c in _json(["glab", "api", "--paginate", "projects/%s/merge_requests/%s/notes?sort=asc" % (pid, pr)]) or []:
            out.append(((c.get("author") or {}).get("username"), c.get("body") or ""))
    return out


# ------------------------------------------------------------------ actions

def action_commands(host, slug, pr, actions, settings):
    """List of (step, argv) that carry out an actions.json plan. Pure: runs nothing."""
    pr = str(pr)
    cmds = []
    comment = actions.get("comment_file")
    status = actions.get("status")
    merge = actions.get("merge")
    if host == "github":
        if comment:
            cmds.append(("comment", ["gh", "pr", "comment", pr, "--repo", slug, "--body-file", comment]))
        edit = []
        for lb in actions.get("labels_add") or []:
            edit += ["--add-label", lb]
        for lb in actions.get("labels_remove") or []:
            edit += ["--remove-label", lb]
        for rv in actions.get("reviewers") or []:
            edit += ["--add-reviewer", rv.lstrip("@")]
        if edit:
            cmds.append(("labels+reviewers", ["gh", "pr", "edit", pr, "--repo", slug] + edit))
        if status:
            cmds.append(("status", ["gh", "api", "-X", "POST", "repos/%s/statuses/%s" % (slug, status["sha"]),
                                    "-f", "state=%s" % status["state"], "-f", "context=%s" % status["name"],
                                    "-f", "description=%s" % status["description"][:140]]))
        if actions.get("approve"):
            cmds.append(("approve", ["gh", "pr", "review", pr, "--repo", slug, "--approve",
                                     "--body", "sdlc-pr-triage: AUTO_MERGE for %s" % merge["sha"][:12]]))
        if merge:
            argv = ["gh", "pr", "merge", pr, "--repo", slug, MERGE_FLAGS.get(merge["method"], "--squash"),
                    "--match-head-commit", merge["sha"]]
            if merge.get("when_checks_pass"):
                argv.append("--auto")
            if merge.get("delete_branch"):
                argv.append("--delete-branch")
            cmds.append(("merge", argv))
    elif host == "gitlab":
        pid = quote(slug, safe="")
        if comment:
            cmds.append(("comment", ["glab", "mr", "note", pr, "-R", slug, "--message", "@" + comment]))
        upd = []
        if actions.get("labels_add"):
            upd += ["--label", ",".join(actions["labels_add"])]
        if actions.get("labels_remove"):
            upd += ["--unlabel", ",".join(actions["labels_remove"])]
        if actions.get("reviewers"):
            upd += ["--reviewer", ",".join("+" + r.lstrip("@") for r in actions["reviewers"])]
        if upd:
            cmds.append(("labels+reviewers", ["glab", "mr", "update", pr, "-R", slug] + upd))
        if status:
            gl_state = {"success": "success", "failure": "failed", "pending": "pending"}[status["state"]]
            cmds.append(("status", ["glab", "api", "-X", "POST", "projects/%s/statuses/%s" % (pid, status["sha"]),
                                    "-f", "state=%s" % gl_state, "-f", "name=%s" % status["name"],
                                    "-f", "description=%s" % status["description"][:140]]))
        if actions.get("approve"):
            cmds.append(("approve", ["glab", "mr", "approve", pr, "-R", slug, "--sha", merge["sha"]]))
        if merge:
            argv = ["glab", "mr", "merge", pr, "-R", slug, "--sha", merge["sha"], "--yes"]
            if merge["method"] == "squash":
                argv.append("--squash")
            elif merge["method"] == "rebase":
                argv.append("--rebase")
            if merge.get("delete_branch"):
                argv.append("--remove-source-branch")
            if merge.get("when_checks_pass"):
                argv.append("--auto-merge")
            cmds.append(("merge", argv))
    else:
        raise HostError("no built-in adapter for repo.host %r: run actions.json with your CI step" % host)
    return cmds


def read_comment_file(argv):
    """glab takes the comment text, not a file: replace '@<file>' with the file's text."""
    out = []
    for a in argv:
        if a.startswith("@") and argv[0] == "glab" and len(out) and out[-1] == "--message":
            with open(a[1:], encoding="utf-8") as fh:
                out.append(fh.read())
        else:
            out.append(a)
    return out


def execute(cmds):
    """Run each command in order. Stops before 'merge' when an earlier step failed. Returns results."""
    results, failed = [], False
    for step, argv in cmds:
        if step == "merge" and failed:
            results.append({"step": step, "ok": False, "detail": "skipped: an earlier step failed"})
            continue
        try:
            code, out, err = _run(read_comment_file(argv), timeout=120)
            ok = code == 0
            detail = (out or err).strip().splitlines()[-1:] or [""]
            results.append({"step": step, "ok": ok, "detail": detail[0][:200]})
        except (HostError, OSError) as exc:
            ok = False
            results.append({"step": step, "ok": False, "detail": str(exc)[:200]})
        if not ok and step != "approve":  # a refused self-approval must not hide the other results
            failed = True
    return results


if __name__ == "__main__":
    if len(sys.argv) == 5 and sys.argv[1] == "facts":
        try:
            print(json.dumps(facts(sys.argv[2], sys.argv[3], sys.argv[4]), indent=2))
        except HostError as exc:
            print("ERROR %s" % exc)
            sys.exit(2)
    else:
        print(__doc__)
        sys.exit(2)
