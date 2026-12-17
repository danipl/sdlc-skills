#!/usr/bin/env python3
"""Make the local stack ready for a manual test, from manual_test.* in .agents/sdlc.yaml.

Safe to run again: it builds / restarts a service only when needed.

Usage:
  env_ready.py [--ticket ID] [--fresh] [--check]

  --fresh   rebuild and restart every service
  --check   read-only: print WOULD lines, change nothing

Output lines (one per line, never interactive):
  ACTION <text>        something it did
  WOULD <text>         something it would do (--check)
  OBSERVED <text>      a fact worth showing
  CARD key=value       values for the environment card
  DECISION <question>  needs the developer's yes (with ON_YES <command>)
  FAILED_STEP=<step>   before RESULT FAIL
Last line: RESULT READY | RESULT NEEDS_DECISION | RESULT FAIL. Exit 0 only for READY.

Config (manual_test):
  services: [{name, cwd, build, start, port, health: {url, expect}, restart_on: [paths],
              install: {when_missing, cmd, cwd}, timeout}]
  or the simple form: start, health: [{url, expect}]
  env_file (loaded into the services' environment), urls (shown on the card), tips.
Every service's state lives in <git-dir>/manual-checks/: <name>.pid, <name>.log, <name>.stamp.
"""
import argparse
import hashlib
import os
import signal
import subprocess
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "sdlc-config", "scripts")))
import sdlc_config  # noqa: E402


def say(line):
    print(line, flush=True)


def git(*args, cwd=None):
    out = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    return out.stdout


def state_dir(root):
    gdir = git("rev-parse", "--absolute-git-dir", cwd=root).strip() or os.path.join(root, ".git")
    path = os.path.join(gdir, "manual-checks")
    os.makedirs(path, exist_ok=True)
    return path


def load_env_file(path):
    env = {}
    if not os.path.isfile(path):
        return env
    with open(path, encoding="utf-8") as fh:
        for raw in fh:
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            key = key.strip().removeprefix("export ").strip()
            value = value.strip()
            if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
                value = value[1:-1]
            env[key] = value
    return env


def probe(health):
    """Return (ok, observed) for one {url, expect} health check."""
    if not health or not health.get("url"):
        return True, "no health check"
    url = health["url"]
    expect = str(health.get("expect") or "HTTP 200")
    try:
        with urllib.request.urlopen(url, timeout=5) as resp:  # noqa: S310 - local URLs from config
            code = resp.status
            body = resp.read(2000).decode("utf-8", "replace")
    except urllib.error.HTTPError as err:
        code, body = err.code, ""
    except Exception:  # noqa: BLE001 - unreachable is a normal state here
        return False, "no answer"
    if expect.startswith("HTTP "):
        want = expect[5:].strip()
        return str(code) == want, "HTTP %s" % code
    return (200 <= code < 400 and expect in body), "HTTP %s, body %r" % (code, body[:80])


def wait_for(health, seconds):
    end = time.time() + seconds
    while time.time() < end:
        ok, _ = probe(health)
        if ok:
            return True
        time.sleep(2)
    return False


class MissingTool(Exception):
    """A system tool the script needs is not installed."""


def listeners(port):
    if not port:
        return []
    try:
        out = subprocess.run(["lsof", "-ti", "tcp:%s" % port, "-sTCP:LISTEN"], capture_output=True, text=True)
    except OSError as exc:
        raise MissingTool("lsof") from exc
    return [int(p) for p in out.stdout.split() if p.strip().isdigit()]


def read_pid(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return int(fh.read().strip())
    except (OSError, ValueError):
        return None


def group_alive(pgid):
    """True while any process of the group we started still runs (the group outlives its shell)."""
    if not pgid:
        return False
    try:
        os.killpg(pgid, 0)
        return True
    except OSError:
        return False


def kill_tree(pgid, wait=10):
    """Stop the whole process group we started (start_new_session: pgid == first pid)."""
    for sig in (signal.SIGTERM, signal.SIGKILL):
        try:
            os.killpg(pgid, sig)
        except OSError:
            return
        end = time.time() + wait
        while time.time() < end and group_alive(pgid):
            time.sleep(0.5)
        if not group_alive(pgid):
            return


def wait_port_free(port, seconds=15):
    end = time.time() + seconds
    while time.time() < end:
        if not listeners(port):
            return True
        time.sleep(0.5)
    return not listeners(port)


def ours(pids, own_pid):
    """True when every listener is in the process group we started (start_new_session: pgid == pid)."""
    if not own_pid:
        return False
    for pid in pids:
        try:
            if os.getpgid(pid) != own_pid:
                return False
        except OSError:
            return False
    return True


def stamp(root, paths):
    h = hashlib.sha256()
    h.update(git("rev-parse", "HEAD", cwd=root).encode())
    h.update(git("diff", "HEAD", "--", *paths, cwd=root).encode())
    h.update(git("ls-files", "--others", "--exclude-standard", "--", *paths, cwd=root).encode())
    return h.hexdigest()


def tail(path, lines=40):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            for line in fh.readlines()[-lines:]:
                say("  | " + line.rstrip())
    except OSError:
        pass


def run_logged(cmd, cwd, env, log):
    with open(log, "w", encoding="utf-8") as fh:
        return subprocess.run(cmd, shell=True, cwd=cwd, env=env, stdout=fh, stderr=subprocess.STDOUT).returncode


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ticket", default="")
    ap.add_argument("--fresh", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    start_ts = time.time()
    actions = []

    def act(text):
        actions.append(text)
        say("ACTION " + text)

    def fail(step):
        say("FAILED_STEP=" + step)
        say("RESULT FAIL")
        return 1

    root = sdlc_config.repo_root()
    cfg = sdlc_config.load(root)
    mt = sdlc_config.get(cfg, "manual_test", {}) or {}
    m = state_dir(root)
    env = dict(os.environ)
    env.update(load_env_file(os.path.join(root, mt.get("env_file") or ".env")))

    for cmd in sdlc_config.as_list(sdlc_config.get(cfg, "commands.toolchain")):
        if subprocess.run(cmd, shell=True, cwd=root, capture_output=True).returncode != 0:
            say("OBSERVED toolchain command failed: " + cmd)
            return fail("toolchain")
    services = mt.get("services") or []

    if not services and mt.get("start"):
        health = mt.get("health") or []
        all_ok = all(probe(h)[0] for h in health) if health else False
        if args.check:
            say("WOULD %s: %s" % ("keep the running stack" if all_ok and not args.fresh else "run", mt["start"]))
            say("RESULT READY")
            return 0
        if args.fresh or not all_ok:
            act("start the stack: " + mt["start"])
            if run_logged(mt["start"], root, env, os.path.join(m, "stack.log")) != 0:
                tail(os.path.join(m, "stack.log"))
                return fail("stack-start")
            for h in health:
                if not wait_for(h, int(mt.get("timeout") or 300)):
                    say("OBSERVED not healthy: %s (%s)" % (h.get("url"), probe(h)[1]))
                    tail(os.path.join(m, "stack.log"))
                    return fail("stack-health")
        say("CARD stack_log=%s" % os.path.join(m, "stack.log"))
    elif not services:
        say("OBSERVED manual_test has no services and no start command; nothing to start")

    decision = None
    for svc in services:
        name = svc.get("name") or "service"
        cwd = os.path.join(root, svc.get("cwd") or ".")
        port = svc.get("port")
        health = svc.get("health") or ({"url": "http://localhost:%s" % port, "expect": "HTTP 200"} if port else None)
        pid_file = os.path.join(m, name + ".pid")
        log = os.path.join(m, name + ".log")
        stamp_file = os.path.join(m, name + ".stamp")
        own_pid = read_pid(pid_file)
        if health:
            healthy, observed = probe(health)
        else:
            healthy = group_alive(own_pid)
            observed = "running (no health check)" if healthy else "not running (no health check)"
        paths = svc.get("restart_on") or []
        new_stamp = stamp(root, paths) if paths else ""
        old_stamp = open(stamp_file, encoding="utf-8").read().strip() if os.path.isfile(stamp_file) else ""
        changed = bool(paths) and new_stamp != old_stamp
        need = args.fresh or not healthy or changed
        holders = listeners(port)
        foreign = [p for p in holders if not ours([p], own_pid)]

        install = svc.get("install") or {}
        missing = install.get("when_missing") and not os.path.exists(os.path.join(root, install["when_missing"]))

        if args.check:
            if missing:
                say("WOULD %s: %s" % (name, install.get("cmd")))
            if need:
                why = "fresh" if args.fresh else ("not healthy: " + observed) if not healthy else "code changed"
                say("WOULD %s: build and (re)start on port %s (%s)" % (name, port, why))
            else:
                say("WOULD %s: keep running on port %s" % (name, port))
            if need and foreign:
                say("WOULD ask before stopping PID(s) %s on port %s (not started by this checkout)" % (foreign, port))
            continue

        if need and foreign:
            decision = (name, port, foreign)
            break

        if missing:
            act("%s: %s" % (name, install.get("cmd")))
            icwd = os.path.join(root, install.get("cwd") or svc.get("cwd") or ".")
            ilog = os.path.join(m, name + "-install.log")
            if run_logged(install["cmd"], icwd, env, ilog) != 0:
                tail(ilog)
                return fail(name + "-install")

        if need:
            if own_pid:
                kill_tree(own_pid)
            if os.path.exists(pid_file):
                os.remove(pid_file)
            if port and not wait_port_free(port):
                say("OBSERVED port %s is still in use after stopping %s: %s" % (port, name, listeners(port)))
                return fail(name + "-port-busy")
            if svc.get("build"):
                act("build " + name)
                blog = os.path.join(m, name + "-build.log")
                if run_logged(svc["build"], cwd, env, blog) != 0:
                    tail(blog)
                    return fail(name + "-build")
            act("start " + name)
            with open(log, "w", encoding="utf-8") as fh:
                proc = subprocess.Popen(  # noqa: S602 - command comes from the project's own config
                    svc["start"], shell=True, cwd=cwd, env=env, stdout=fh, stderr=subprocess.STDOUT,
                    stdin=subprocess.DEVNULL, start_new_session=True,
                )
            with open(pid_file, "w", encoding="utf-8") as fh:
                fh.write(str(proc.pid))
            if health and not wait_for(health, int(svc.get("timeout") or 60)):
                say("OBSERVED %s not healthy: %s" % (name, probe(health)[1]))
                tail(log)
                return fail(name + "-start")
            if not health:
                time.sleep(3)
                if not group_alive(proc.pid):
                    say("OBSERVED %s exited right after start" % name)
                    tail(log)
                    return fail(name + "-start")
            if paths:
                with open(stamp_file, "w", encoding="utf-8") as fh:
                    fh.write(new_stamp)

        if health:
            say("CARD %s_url=%s" % (name, health.get("url")))
        say("CARD %s_log=%s" % (name, log))

    if args.check:
        say("RESULT READY")
        return 0

    if decision:
        name, port, pids = decision
        cmds = []
        for pid in pids:
            cmd = subprocess.run(["ps", "-o", "command=", "-p", str(pid)], capture_output=True, text=True).stdout.strip()
            cmds.append("%s (%s)" % (pid, cmd[:80]))
        say("DECISION Port %s (%s) is held by a process this checkout did not start: %s. Stop it so the %s from this branch can start?"
            % (port, name, ", ".join(cmds), name))
        say("ON_YES kill %s" % " ".join(str(p) for p in pids))
        say("RESULT NEEDS_DECISION")
        return 3

    for key, url in (mt.get("urls") or {}).items():
        say("CARD url_%s=%s" % (key, url))
    for tip in mt.get("tips") or []:
        say("CARD tip=%s" % tip)
    say("CARD ticket=%s" % (args.ticket or "none"))
    say("CARD state_dir=%s" % m)
    say("CARD setup_seconds=%d" % int(time.time() - start_ts))
    say("CARD actions=%s" % (", ".join(actions) or "nothing to do"))
    say("RESULT READY")
    return 0


def entry():
    try:
        return main()
    except MissingTool as exc:
        say("OBSERVED %s is not installed (run the sdlc-config doctor: doctor.py)" % exc)
        say("FAILED_STEP=%s-missing" % exc)
        say("RESULT FAIL")
        return 1


if __name__ == "__main__":
    sys.exit(entry())
