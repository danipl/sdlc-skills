#!/usr/bin/env python3
"""Stop the services that env_ready.py started for this checkout.

Stops only processes whose PID file is in <git-dir>/manual-checks/ (and their process group).
Never stops a process another checkout started. With the simple config form (manual_test.stop and no
services), runs manual_test.stop instead.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "sdlc-config", "scripts")))
sys.path.insert(0, HERE)
import sdlc_config  # noqa: E402
from env_ready import kill_tree, read_pid, state_dir  # noqa: E402


def main():
    root = sdlc_config.repo_root()
    cfg = sdlc_config.load(root)
    mt = sdlc_config.get(cfg, "manual_test", {}) or {}
    m = state_dir(root)
    services = mt.get("services") or []

    if not services and mt.get("stop"):
        rc = subprocess.run(mt["stop"], shell=True, cwd=root).returncode
        print("Ran: %s (exit %d)" % (mt["stop"], rc))
        return rc

    stopped = []
    for svc in services:
        name = svc.get("name") or "service"
        pid_file = os.path.join(m, name + ".pid")
        pid = read_pid(pid_file)
        if not pid:
            continue
        kill_tree(pid)
        os.remove(pid_file)
        stopped.append("%s (PID %d, port %s)" % (name, pid, svc.get("port", "-")))
    print("Stopped: " + (", ".join(stopped) if stopped else "nothing (no service started by this checkout)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
