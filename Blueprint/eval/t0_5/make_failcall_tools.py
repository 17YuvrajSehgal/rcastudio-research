#!/usr/bin/env python3
"""make_failcall_tools.py - write the decision tool of the T0.5 blueprints whose signal is ONE system call failing with
ONE error code (75 sem_leak, 76 inotify_limit, 77 disk_read_errors, 78 stale_lock), from one template, so the four
tools stay alike. Each tool is a standalone file in its blueprint folder (folders are self-contained); the shared
helper scripts (extract_slice.sh, idx_*.py) are copied from blueprint 74. Run from the repo root.

Bars (set 13-12-2026 from the mechanism, before any labelled run was tested; the first look of one C run per
problem showed only which call fails, research-docs/docs/t0_5-firstlook.md):
  MIN_FAIL 20   failures of the call for one process in the 20 s slice (one a second)
  MAX_BASE 2    ... and at most this many in the baseline: a process that always fails this way is not a change
"""
import os
import shutil

TEMPLATE = '''#!/usr/bin/env python3
# {tool} - {purpose}
#
{mech}
#
# For each process seen in the baseline: how often {calls_txt} failed with {errname} ({errno}), in the suspect slice
# and in the baseline, and how many of those calls it made. A process that only appeared in the suspect slice is
# not counted (a new process is not a change of an existing one).
#
# Usage:
#   python3 {tool} <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   python3 {tool} --selftest
#   both slices: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt '{ev}'
import re
import sys
from collections import Counter

MIN_FAIL = 20   # failures for one process in the slice (one a second over 20 s)
MAX_BASE = 2    # ... and at most this many in the baseline
# Bars set 13-12-2026 from the mechanism, before any labelled run was tested (T0.5; the first look of one C run
# showed only which call fails: {firstlook}).
CALLS = {calls!r}
ERRNO = "{errno}"
LINE = re.compile(r'^\\[[\\d:.]+\\] \\([^)]*\\) \\S+ syscall_exit_(\\w+): \\{{ cpu_id = \\d+ \\}}, \\{{ pid = (\\d+), tid = \\d+, '
                  r'procname = "([^"]*)".*?\\{{ ret = (-?\\d+)')
ANY = re.compile(r'\\{{ pid = (\\d+), tid = \\d+, procname = "([^"]*)"')


def read(lines):
    fail, calls, names = Counter(), Counter(), {{}}
    for line in lines:
        m = LINE.match(line)
        if m:
            sc, pid, name, ret = m.groups()
            names[pid] = name
            if sc in CALLS:
                calls[pid] += 1
                if ret == ERRNO:
                    fail[pid] += 1
            continue
        a = ANY.search(line)
        if a:
            names[a.group(1)] = a.group(2)
    return fail, calls, names


def report(b, f, secs):
    bfail, bcalls, bnames = b
    ffail, fcalls, fnames = f
    rows = sorted(((ffail[p], p, fnames.get(p, "?"), bfail[p], fcalls[p], bcalls[p]) for p in fcalls if p in bnames),
                  reverse=True)
    print(f"{{'pid':>8}} {{'process':16}} {{'failed {errname}':>12}} {{'before':>7}} {{'calls':>8}} {{'calls before':>12}}")
    for n, pid, name, bn, c, bc in rows[:8]:
        print(f"{{pid:>8}} {{name[:16]:16}} {{n:>12}} {{bn:>7}} {{c:>8}} {{bc:>12}}")
    hit = [r for r in rows if r[0] >= MIN_FAIL and r[3] <= MAX_BASE]
    if hit:
        n, pid, name, bn, c, bc = hit[0]
        print(f"VERDICT: {yes}: {{name}} (pid {{pid}}) had {{n}} of {{c}} {calls_txt} calls fail with {errname} in {{secs:g}} s "
              f"({{bn}} before, of {{bc}})")
    elif rows:
        n, pid, name, bn, c, bc = rows[0]
        print(f"VERDICT: {no} (most: {{name}} (pid {{pid}}) {{n}} failures with {errname}, {{bn}} before; the bars are "
              f"{{MIN_FAIL}} in the slice and at most {{MAX_BASE}} before)")
    else:
        print("VERDICT: {no} (no process seen in the baseline made these calls)")


def selftest():
    def ex(t, sc, ret, pid="10", name="p"):
        return (f'[00:00:{{t:09.6f}}] (+0.0) h syscall_exit_{{sc}}: {{{{ cpu_id = 0 }}}}, {{{{ pid = {{pid}}, tid = {{pid}}, '
                f'procname = "{{name}}" }}}}, {{{{ ret = {{ret}} }}}}')
    sc = CALLS[0]
    base = [ex(i * 0.1, sc, 0) for i in range(100)]
    fault = [ex(i * 0.1, sc, ERRNO) for i in range(40)] + base
    import io, contextlib
    for f, want in ((fault, "{yes}"), (base, "{no}")):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            report(read(base), read(f), 20)
        assert want in buf.getvalue(), buf.getvalue()
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):       # always failing before: not a change
        report(read(fault), read(fault), 20)
    assert "{no}" in buf.getvalue(), buf.getvalue()
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit()
    if len(sys.argv) != 4:
        sys.exit("usage: {tool} <baseline_slice> <fault_slice> <secs>")
    report(read(open(sys.argv[1], errors="replace")), read(open(sys.argv[2], errors="replace")), float(sys.argv[3]))
'''

TOOLS = [
    dict(folder="75_sem_leak", tool="sem_fail.py",
         purpose="find a process that cannot get a new System V semaphore set because the host's limit is used up.",
         mech="# A System V semaphore set lives until someone removes it (semctl IPC_RMID); a program that creates sets and\n"
              "# never removes them leaks them. When the host's limit (kernel.sem, SEMMNI sets) is reached, semget fails\n"
              "# with ENOSPC (-28) for everyone, while every other resource is fine.",
         calls=("semget",), calls_txt="semget", errno="-28", errname="ENOSPC",
         ev="syscall_exit_(semget|semctl)", firstlook="0 semget -28 before, 800 during",
         yes="SEMAPHORE SETS ARE USED UP", no="NO SEMAPHORE LIMIT HIT"),
    dict(folder="76_inotify_limit", tool="watch_fail.py",
         purpose="find a process that cannot add an inotify watch because the user's watch limit is used up.",
         mech="# Each inotify watch counts against the user's limit (fs.inotify.max_user_watches). A program that adds watches\n"
              "# and never removes them uses the limit up; then inotify_add_watch fails with ENOSPC (-28) although the\n"
              "# disk and memory are free.",
         calls=("inotify_add_watch",), calls_txt="inotify_add_watch", errno="-28", errname="ENOSPC",
         ev="syscall_exit_(inotify_add_watch|inotify_rm_watch)", firstlook="0 inotify_add_watch -28 before, 800 during",
         yes="INOTIFY WATCHES ARE USED UP", no="NO INOTIFY LIMIT HIT"),
    dict(folder="77_disk_read_errors", tool="read_eio.py",
         purpose="find a process whose reads fail with I/O errors from the device.",
         mech="# When the device returns an error for a block (a bad sector, a failing disk, a device-mapper error target),\n"
              "# the kernel fails the read with EIO (-5). The program sees failed reads on some offsets of a file while\n"
              "# reads elsewhere work.",
         calls=("read", "pread64", "readv"), calls_txt="read", errno="-5", errname="EIO",
         ev="syscall_exit_(read|pread64|readv)", firstlook="0 pread64 -5 before, 3,473 during",
         yes="READS FAIL WITH I/O ERRORS", no="NO READ I/O ERRORS"),
    dict(folder="78_stale_lock", tool="lock_exists.py",
         purpose="find a process that keeps failing to create a lock file because one is already there (a stale lock).",
         mech="# A lock file is taken by creating it with O_CREAT|O_EXCL: the create fails with EEXIST (-17) while the file\n"
              "# exists. If the holder died without removing it, the lock is stale: every later taker fails again and again\n"
              "# and waits or gives up, although no process holds it.",
         calls=("openat", "open", "creat", "mkdir", "mkdirat"), calls_txt="create", errno="-17", errname="EEXIST",
         ev="syscall_exit_(openat|open|creat|mkdir|mkdirat)", firstlook="0 openat -17 before, 7,917 during",
         yes="A LOCK FILE IS ALREADY THERE", no="NO STALE LOCK"),
]

SHARED = ("extract_slice.sh", "idx_summary.py", "idx_slice.py", "idx_dump.py")
if __name__ == "__main__":
    for t in TOOLS:
        d = f"Blueprint/latency/{t['folder']}/tools"
        os.makedirs(d, exist_ok=True)
        with open(f"{d}/{t['tool']}", "w", newline="\n") as fh:
            fh.write(TEMPLATE.format(**t))
        for s in SHARED:
            shutil.copy2(f"Blueprint/latency/74_writeback_throttle/tools/{s}", f"{d}/{s}")
        print("wrote", f"{d}/{t['tool']}")
