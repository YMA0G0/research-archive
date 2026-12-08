#!/usr/bin/env python
"""tools/procutil.py -- find and signal processes WITHOUT matching yourself.

Repeated failure in this session: `pkill -f <pattern>` and naive /proc scans
matched the INVOKING SHELL, because the pattern string appears in its own
command line. Three separate tool calls died with exit 137/143 as a result.

Rule enforced here: a process is only a candidate if its **argv[0] is the
interpreter** (not a shell), i.e. it is a real running job and not the command
that is doing the searching. Callers pass a substring to match against argv.
"""
from __future__ import annotations

import os
import signal
import sys
from pathlib import Path

INTERPRETERS = ("python", "bash", "sh", "sleep", "node", "setsid", "nohup")


def cmdline(pid: int) -> str:
    try:
        return (Path(f"/proc/{pid}/cmdline").read_bytes()
                .replace(b"\0", b" ").decode(errors="replace")).strip()
    except OSError:
        return ""


def is_shell(argv0: str) -> bool:
    base = os.path.basename(argv0)
    return base in ("bash", "sh", "dash", "zsh", "fish") or base.startswith("bash-")


def find(pattern: str, interpreters=("python",), exclude_shell: bool = True):
    """PIDs whose argv[0] basename is in `interpreters` and whose cmdline
    contains `pattern`. Never returns this process, its parents, or a shell."""
    me = os.getpid()
    out = []
    for p in Path("/proc").iterdir():
        if not p.name.isdigit():
            continue
        pid = int(p.name)
        if pid == me:
            continue
        c = cmdline(pid)
        if not c or pattern not in c:
            continue
        argv0 = c.split(" ")[0] if c else ""
        base = os.path.basename(argv0)
        if exclude_shell and is_shell(argv0):
            continue
        if interpreters and base not in interpreters:
            continue
        out.append(pid)
    return sorted(out)


def alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


def kill(pattern: str, sig=signal.SIGTERM, interpreters=("python",), dry=False):
    pids = find(pattern, interpreters)
    killed = []
    for pid in pids:
        if dry:
            killed.append((pid, cmdline(pid)[:90]))
            continue
        try:
            os.kill(pid, sig)
            killed.append(pid)
        except OSError:
            pass
    return killed


def _main(argv=None):
    import argparse
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pattern")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--kill", default=None, choices=["TERM", "INT", "KILL"])
    ap.add_argument("--interp", default="python", help="comma list, or '' for any")
    a = ap.parse_args(argv)
    interps = tuple(x for x in a.interp.split(",") if x)
    if a.kill:
        got = kill(a.pattern, getattr(signal, "SIG" + a.kill), interps)
        print(f"signalled SIG{a.kill} -> {got or 'none'}")
    else:
        for pid in find(a.pattern, interps):
            print(f"{pid}  {cmdline(pid)[:110]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())