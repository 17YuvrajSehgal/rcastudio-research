#!/usr/bin/env python3
# lock_exists.py - find a process that keeps failing to create a lock file because one is already there (a stale lock).
#
# A lock file is taken by creating it with O_CREAT|O_EXCL: the create fails with EEXIST (-17) while the file
# exists. If the holder died without removing it, the lock is stale: every later taker fails again and again
# and waits or gives up, although no process holds it.
#
# For each process seen in the baseline: how often create failed with EEXIST (-17), in the suspect slice
# and in the baseline, and how many of those calls it made. A process that only appeared in the suspect slice is
# not counted (a new process is not a change of an existing one).
#
# Usage:
#   python3 lock_exists.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   python3 lock_exists.py --selftest
#   both slices: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt 'syscall_exit_(openat|open|creat|mkdir|mkdirat)|sched_switch'
#   (sched_switch names every process that ran, so a process that existed before but made none of the counted
#   calls still counts as seen in the baseline; added 13-12-2026 after tools 82, 98 and 99 missed their own program)
import re
import sys
from collections import Counter

MIN_FAIL = 20   # failures for one process in the slice (one a second over 20 s)
MAX_BASE = 2    # ... and at most this many in the baseline
# Bars set 13-12-2026 from the mechanism, before any labelled run was tested (T0.5; the first look of one C run
# showed only which call fails: 0 openat -17 before, 7,917 during).
CALLS = ('openat', 'open', 'creat', 'mkdir', 'mkdirat')
ERRNO = "-17"
LINE = re.compile(r'^\[[\d:.]+\] \([^)]*\) \S+ syscall_exit_(\w+): \{ cpu_id = \d+ \}, \{ pid = (\d+), tid = \d+, '
                  r'procname = "([^"]*)".*?\{ ret = (-?\d+)')
ANY = re.compile(r'\{ pid = (\d+), tid = \d+, procname = "([^"]*)"')


def read(lines):
    fail, calls, names = Counter(), Counter(), {}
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
    print(f"{'pid':>8} {'process':16} {'failed EEXIST':>12} {'before':>7} {'calls':>8} {'calls before':>12}")
    for n, pid, name, bn, c, bc in rows[:8]:
        print(f"{pid:>8} {name[:16]:16} {n:>12} {bn:>7} {c:>8} {bc:>12}")
    hit = [r for r in rows if r[0] >= MIN_FAIL and r[3] <= MAX_BASE]
    if hit:
        n, pid, name, bn, c, bc = hit[0]
        print(f"VERDICT: A LOCK FILE IS ALREADY THERE: {name} (pid {pid}) had {n} of {c} create calls fail with EEXIST in {secs:g} s "
              f"({bn} before, of {bc})")
    elif rows:
        n, pid, name, bn, c, bc = rows[0]
        print(f"VERDICT: NO STALE LOCK (most: {name} (pid {pid}) {n} failures with EEXIST, {bn} before; the bars are "
              f"{MIN_FAIL} in the slice and at most {MAX_BASE} before)")
    else:
        print("VERDICT: NO STALE LOCK (no process seen in the baseline made these calls)")


def selftest():
    def ex(t, sc, ret, pid="10", name="p"):
        return (f'[00:00:{t:09.6f}] (+0.0) h syscall_exit_{sc}: {{ cpu_id = 0 }}, {{ pid = {pid}, tid = {pid}, '
                f'procname = "{name}" }}, {{ ret = {ret} }}')
    sc = CALLS[0]
    base = [ex(i * 0.1, sc, 0) for i in range(100)]
    fault = [ex(i * 0.1, sc, ERRNO) for i in range(40)] + base
    import io, contextlib
    for f, want in ((fault, "A LOCK FILE IS ALREADY THERE"), (base, "NO STALE LOCK")):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            report(read(base), read(f), 20)
        assert want in buf.getvalue(), buf.getvalue()
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):       # always failing before: not a change
        report(read(fault), read(fault), 20)
    assert "NO STALE LOCK" in buf.getvalue(), buf.getvalue()
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit()
    if len(sys.argv) != 4:
        sys.exit("usage: lock_exists.py <baseline_slice> <fault_slice> <secs>")
    report(read(open(sys.argv[1], errors="replace")), read(open(sys.argv[2], errors="replace")), float(sys.argv[3]))
