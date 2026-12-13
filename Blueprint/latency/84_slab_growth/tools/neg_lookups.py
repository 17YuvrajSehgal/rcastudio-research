#!/usr/bin/env python3
# neg_lookups.py - find a process looking up names that do not exist at a huge rate (kernel slab growth from
# negative dentries).
#
# The kernel remembers a failed name lookup as a "negative dentry" so the next lookup of that name is fast. A
# process that looks up NEW names that do not exist, without end (temporary names, cache keys tried as files),
# makes a new negative dentry each time. They are kernel memory (slab) charged to the process's memory group: the
# group's memory grows while the process's own memory stays flat, and the kernel spends time reclaiming them.
#
# Per process seen in the baseline:
#   failed lookups   stat-type and open calls returning -2 (ENOENT), now and before
#
# Usage:
#   python3 neg_lookups.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   python3 neg_lookups.py --selftest
#   both slices: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt \
#     'syscall_exit_(newfstatat|statx|newlstat|openat|open|access|faccessat)|sched_switch'
#   (sched_switch names every process that ran, so a process that existed before but made none of the counted
#   calls still counts as seen in the baseline; added 13-12-2026 after tools 82, 98 and 99 missed their own program)
import re
import sys
from collections import Counter

MIN_FAILED = 50000  # failed lookups of one process in the slice (2,500 a second: far above a config search)
MIN_RISE = 10.0     # ... at least this many times its baseline (a process that always probes is not a change)
# Bars set 13-12-2026 from the mechanism, before any labelled run was tested (T0.5; the first look of one C run
# showed newfstatat -2 0 -> 4.2 million in 20 s).
CALLS = ("newfstatat", "statx", "newlstat", "openat", "open", "access", "faccessat")
LINE = re.compile(r'^\[[\d:.]+\] \([^)]*\) \S+ syscall_exit_(\w+): \{ cpu_id = \d+ \}, \{ pid = (\d+), tid = \d+, '
                  r'procname = "([^"]*)".*?\{ ret = (-?\d+)')
ANY = re.compile(r'\{ pid = (\d+), tid = \d+, procname = "([^"]*)"')


def read(lines):
    fail, names = Counter(), {}
    for line in lines:
        m = LINE.match(line)
        if m:
            sc, pid, name, ret = m.groups()
            names[pid] = name
            if sc in CALLS and ret == "-2":
                fail[pid] += 1
            continue
        a = ANY.search(line)
        if a:
            names[a.group(1)] = a.group(2)
    return fail, names


def report(b, f, secs):
    bf, bnames = b
    ff, fnames = f
    rows = sorted(((n, p, fnames.get(p, "?"), bf[p], n / max(bf[p], 1)) for p, n in ff.items() if p in bnames), reverse=True)
    print(f"{'pid':>8} {'process':16} {'failed lookups':>14} {'before':>8} {'rise':>8}")
    for n, p, name, bn, rise in rows[:8]:
        print(f"{p:>8} {name[:16]:16} {n:>14} {bn:>8} {rise:>8.1f}")
    hit = [r for r in rows if r[0] >= MIN_FAILED and r[4] >= MIN_RISE]
    if hit:
        n, p, name, bn, rise = hit[0]
        print(f"VERDICT: NEGATIVE LOOKUPS FILL KERNEL MEMORY: {name} (pid {p}) looked up {n} names that do not exist in "
              f"{secs:g} s, {n / secs:.0f} a second ({bn} before)")
    elif rows:
        n, p, name, bn, rise = rows[0]
        print(f"VERDICT: NO NEGATIVE-LOOKUP STORM (most: {name} (pid {p}) {n} failed lookups, {bn} before; the bars are "
              f"{MIN_FAILED} in the slice and x{MIN_RISE:g} the baseline)")
    else:
        print("VERDICT: NO NEGATIVE-LOOKUP STORM (no failed lookups by a process seen in the baseline)")


def selftest():
    def ex(t, ret, pid=10):
        return (f'[00:00:{t:09.6f}] (+0.0) h syscall_exit_newfstatat: {{ cpu_id = 0 }}, {{ pid = {pid}, tid = {pid}, '
                f'procname = "svc" }}, {{ ret = {ret}, statbuf = 0 }}')
    base = [ex(i * 0.1, -2) for i in range(10)] + [ex(i * 0.1, 0) for i in range(10)]
    fault = base + [ex(i * 0.0001, -2) for i in range(60000)]
    import io, contextlib
    for f, want in ((fault, "NEGATIVE LOOKUPS FILL"), (base, "NO NEGATIVE-LOOKUP STORM")):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            report(read(base), read(f), 20)
        assert want in buf.getvalue(), buf.getvalue()
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit()
    if len(sys.argv) != 4:
        sys.exit("usage: neg_lookups.py <baseline_slice> <fault_slice> <secs>")
    report(read(open(sys.argv[1], errors="replace")), read(open(sys.argv[2], errors="replace")), float(sys.argv[3]))
