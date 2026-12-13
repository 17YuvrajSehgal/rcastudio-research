#!/usr/bin/env python3
# trim_rate.py - find a process that hands freed memory back to the kernel after nearly every request (trim storm).
#
# A memory allocator keeps freed memory to reuse it. Set to trim at once (glibc M_TRIM_THRESHOLD 0, a small
# M_MMAP_THRESHOLD, or a runtime returning memory eagerly), it gives the pages back after each free: madvise
# (MADV_DONTNEED) or a heap shrink, and the next request faults the same pages in again. The work is the same; the
# kernel does page-table and fault work on every request.
#
# Per process seen in the baseline:
#   madvise calls   syscall_entry_madvise it made, now and before (all advice values: DONTNEED and FREE both trim)
#   munmap calls    syscall_entry_munmap, now and before (an allocator may unmap instead)
#
# Usage:
#   python3 trim_rate.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   python3 trim_rate.py --selftest
#   both slices: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt 'syscall_entry_(madvise|munmap|brk)'
import re
import sys
from collections import Counter

MIN_RETURNS = 1000  # madvise + munmap calls of one process in the slice (50 a second)
MIN_RISE = 10.0     # ... at least this many times its baseline rate (a runtime that always trims is not a change)
# Bars set 13-12-2026 from the mechanism, before any labelled run was tested (T0.5; the first look of one C run
# showed the program's madvise 0 -> 8,000 in 20 s, one per request).
LINE = re.compile(r'^\[[\d:.]+\] \([^)]*\) \S+ syscall_entry_(madvise|munmap): \{ cpu_id = \d+ \}, \{ pid = (\d+), '
                  r'tid = \d+, procname = "([^"]*)"')
ANY = re.compile(r'\{ pid = (\d+), tid = \d+, procname = "([^"]*)"')


def read(lines):
    madv, unmap, names = Counter(), Counter(), {}
    for line in lines:
        m = LINE.match(line)
        if m:
            sc, pid, name = m.groups()
            (madv if sc == "madvise" else unmap)[pid] += 1; names[pid] = name
            continue
        a = ANY.search(line)
        if a:
            names[a.group(1)] = a.group(2)
    return madv, unmap, names


def report(b, f, secs):
    bm, bu, bnames = b
    fm, fu, fnames = f
    rows = []
    for p in set(fm) | set(fu):
        if p not in bnames:               # not seen in the baseline: a new process is not a change
            continue
        n, bn = fm[p] + fu[p], bm[p] + bu[p]
        rows.append((n, p, fnames.get(p, "?"), fm[p], fu[p], bn, n / max(bn, 1)))
    rows.sort(reverse=True)
    print(f"{'pid':>8} {'process':16} {'returns':>8} {'madvise':>8} {'munmap':>7} {'before':>7} {'rise':>6}")
    for n, p, name, m, u, bn, rise in rows[:8]:
        print(f"{p:>8} {name[:16]:16} {n:>8} {m:>8} {u:>7} {bn:>7} {rise:>6.1f}")
    hit = [r for r in rows if r[0] >= MIN_RETURNS and r[6] >= MIN_RISE]
    if hit:
        n, p, name, m, u, bn, rise = hit[0]
        print(f"VERDICT: MEMORY IS HANDED BACK ON EVERY REQUEST: {name} (pid {p}) returned memory {n} times in {secs:g} s "
              f"({m} madvise, {u} munmap; {bn} before, x{rise:.0f})")
    elif rows:
        n, p, name, m, u, bn, rise = rows[0]
        print(f"VERDICT: NO TRIM STORM (most: {name} (pid {p}) {n} returns, {bn} before; the bars are {MIN_RETURNS} in the "
              f"slice and x{MIN_RISE:g} the baseline)")
    else:
        print("VERDICT: NO TRIM STORM (no process seen in the baseline returned memory)")


def selftest():
    def en(t, sc, pid=10):
        return (f'[00:00:{t:09.6f}] (+0.0) h syscall_entry_{sc}: {{ cpu_id = 0 }}, {{ pid = {pid}, tid = {pid}, '
                f'procname = "svc" }}, {{ start = 0, len_in = 1048576, behavior = 4 }}')
    base = [en(i * 0.1, "munmap") for i in range(20)]
    fault = base + [en(i * 0.002, "madvise") for i in range(5000)]
    import io, contextlib
    for f, want in ((fault, "MEMORY IS HANDED BACK"), (base, "NO TRIM STORM")):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            report(read(base), read(f), 20)
        assert want in buf.getvalue(), buf.getvalue()
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit()
    if len(sys.argv) != 4:
        sys.exit("usage: trim_rate.py <baseline_slice> <fault_slice> <secs>")
    report(read(open(sys.argv[1], errors="replace")), read(open(sys.argv[2], errors="replace")), float(sys.argv[3]))
