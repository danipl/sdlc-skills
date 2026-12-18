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


def _json_values(text):
    """Every JSON value in text. `--paginate` prints one value per page, back to back."""
    dec, i, out = json.JSONDecoder(), 0, []
    text = text or ""
    while True:
        while i < len(text) and text[i].isspace():
            i += 1
        if i >= len(text):
            return out
        val, i = dec.raw_decode(text, i)
        out.append(val)


def _json_pages(argv):
    """The items of a paginated list call, from all pages."""
    code, out, err = _run(argv)
    if code != 0:
        raise HostError("%s failed: %s" % (" ".join(argv[:3]), (err or out).strip()[:200]))
    try:
        values = _json_values(out)
    except ValueError:
        raise HostError("%s did not return JSON" % " ".join(argv[:3]))
    items = []
    for v in values:
        items.extend(v if isinstance(v, list) else [v])
    return items


def _github_checks(slug, pr):
    """Required checks; all checks when none are required; None when they cannot be read.

    gh pr checks exits 1 (failed) or 8 (pending) and still prints JSON. It also exits 1 with nothing on
    stdout when there are no (required) checks or when the call itself fails: that is never a pass.
    """
    def read(extra):
        code, out, _ = _run(["gh", "pr", "checks", str(pr), "--repo", slug] + extra + ["--json", "name,state,bucket"])
        if code not in (0, 1, 8) or not out.strip():
            return None
        try:
            val = json.loads(out)
        except ValueError:
            return None
        return val if isinstance(val, list) else None

    required = read(["--required"])
    if required:
        return required
    return read([]) or None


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
    checks = _github_checks(slug, pr)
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
                        if r.get("state") == "APPROVED" and (r.get("commit") or {}).get("oid") == head})
    state_map = {"pass": "SUCCESS", "fail": "FAILURE", "pending": "PENDING", "skipping": "SKIPPED", "cancel": "FAILURE"}
    mergeable = {"MERGEABLE": True, "CONFLICTING": False}.get(v.get("mergeable"))
    return {
        "schema": "pr-context/v1", "host": "github", "number": v.get("number"), "url": v.get("url"),
        "title": v.get("title"), "branch": v.get("headRefName"), "head_sha": head, "base_sha": v.get("baseRefOid"),
        "author": (v.get("author") or {}).get("login"), "from_fork": bool(v.get("isCrossRepository")),
        "draft": bool(v.get("isDraft")), "mergeable": mergeable,
        "labels": [lb.get("name") for lb in v.get("labels") or []],
        "unresolved_threads": unresolved, "approvals": [a for a in approvals if a],
        "checks": None if checks is None else [{"name": c.get("name"), "required": True, "sha": head,
                                                 "state": state_map.get(c.get("bucket"), "PENDING")} for c in checks],
    }


def _gitlab_facts(slug, pr):
    pid = quote(slug, safe="")
    mr = _json(["glab", "api", "projects/%s/merge_requests/%s" % (pid, pr)])
    appr = _json(["glab", "api", "projects/%s/merge_requests/%s/approvals" % (pid, pr)]) or {}
    head = mr.get("sha")
    pipe = mr.get("head_pipeline") or {}
    checks = None  # no head pipeline, or its jobs cannot be read: NOT_CHECKED, never a pass
    if pipe.get("id"):
        try:
            jobs = _json_pages(["glab", "api", "--paginate",
                                "projects/%s/pipelines/%s/jobs?per_page=100" % (pid, pipe["id"])])
            checks = [gitlab_job_check(j, pipe.get("sha") or head) for j in jobs if isinstance(j, dict)]
        except HostError:
            checks = None
    return {
        "schema": "pr-context/v1", "host": "gitlab", "number": mr.get("iid"), "url": mr.get("web_url"),
        "title": mr.get("title"), "branch": mr.get("source_branch"), "head_sha": head,
        "base_sha": (mr.get("diff_refs") or {}).get("base_sha"),
        "author": (mr.get("author") or {}).get("username"),
        "from_fork": mr.get("source_project_id") != mr.get("target_project_id"),
        "draft": bool(mr.get("draft") or mr.get("work_in_progress")), "mergeable": gitlab_mergeable(mr),
        "labels": list(mr.get("labels") or []),
        "unresolved_threads": None if mr.get("blocking_discussions_resolved") is None
        else (0 if mr.get("blocking_discussions_resolved") else 1),
        "approvals": sorted({(a.get("user") or {}).get("username") for a in appr.get("approved_by") or []} - {None}),
        "checks": checks,
    }


GITLAB_JOB_STATE = {"success": "SUCCESS", "failed": "FAILURE", "canceled": "FAILURE", "skipped": "SKIPPED",
                    "manual": "SKIPPED"}


def gitlab_job_check(job, sha):
    """One pipeline job as a check. The triage jobs themselves are dropped later by triage.ignore_checks."""
    state = GITLAB_JOB_STATE.get(job.get("status"), "PENDING")
    if state == "FAILURE" and job.get("allow_failure"):
        state = "SKIPPED"
    return {"name": job.get("name"), "required": True, "sha": sha, "state": state}


def gitlab_mergeable(mr):
    """Conflicts are False; states still being computed are None; other blockers (approvals, pipeline,
    threads) are left to the other prerequisites and the host's own merge rules."""
    if mr.get("has_conflicts"):
        return False
    status = mr.get("detailed_merge_status") or mr.get("merge_status")
    if status in (None, "checking", "unchecked", "preparing", "cannot_be_merged_recheck"):
        return None
    if status in ("cannot_be_merged", "not_open", "conflict"):
        return False
    return True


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
            for c in _json_pages(["gh", "api", "--paginate", path]):
                out.append(((c.get("user") or {}).get("login"), c.get("body") or ""))
    elif host == "gitlab":
        pid = quote(slug, safe="")
        for c in _json_pages(["glab", "api", "--paginate", "projects/%s/merge_requests/%s/notes?sort=asc" % (pid, pr)]):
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
        for lb in actions.get("labels_add") or []:
            cmds.append(("labels-create", ["gh", "label", "create", lb, "--repo", slug, "--force",
                                           "--description", "set by sdlc-pr-triage"]))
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
        for lb in actions.get("labels_add") or []:
            cmds.append(("labels-create", ["glab", "label", "create", "-R", slug, "--name", lb,
                                           "--description", "set by sdlc-pr-triage"]))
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


# Steps whose failure must not stop the merge: a refused self-approval, a label that already exists,
# or a reviewer the host cannot add says nothing about whether the PR is safe to merge.
NON_BLOCKING = ("approve", "labels-create", "labels+reviewers")


def execute(cmds):
    """Run each command in order. Stops before 'merge' when a blocking step failed. Returns results."""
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
        if not ok and step not in NON_BLOCKING:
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
