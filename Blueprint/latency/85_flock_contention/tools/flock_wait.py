#!/usr/bin/env python3
# flock_wait.py - find processes that wait for one file lock (flock) held too long by its holder.
#
# flock(fd, LOCK_EX) blocks until no one else holds the lock on that file. When workers take the same file lock
# around each request and the holder does slow work inside it, they queue: each flock call waits for the holders
# before it, the waits add up, and the work done falls. The wait is inside the flock system call itself (not a
# futex in user space, as for an in-process mutex; not a failing create, as for a lock FILE, blueprint 78).
#
# Per process seen in the baseline:
#   flock calls   count and mean time of flock calls, now and before, and the total time spent in them
#
# Usage:
#   python3 flock_wait.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   python3 flock_wait.py --selftest
#   both slices: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt 'syscall_(entry|exit)_flock|sched_switch'
#   (sched_switch names every process that ran, so a process that existed before but made none of the counted
#   calls still counts as seen in the baseline; added 13-12-2026 after tools 82, 98 and 99 missed their own program)
import re
import sys
from collections import defaultdict

MIN_CALLS = 100      # flock calls of one process in the slice
MIN_MEAN_MS = 2.0    # their mean time in the slice (an uncontended flock takes well under 0.5 ms)
MIN_RISE = 5.0       # ... and this many times the mean before
# Bars set 13-12-2026 from the mechanism, before any tool run on labelled runs (T0.5; call_times.py on fault run 1
# showed flock 0.007-0.21 -> 7 ms mean in C, Go and Python).
LINE = re.compile(r'^\[(\d\d):(\d\d):([\d.]+)\] \([^)]*\) \S+ syscall_(entry|exit)_flock: \{ cpu_id = \d+ \}, '
                  r'\{ pid = (\d+), tid = (\d+), procname = "([^"]*)"')
ANY = re.compile(r'\{ pid = (\d+), tid = \d+, procname = "([^"]*)"')


def read(lines):
    pend, n, tot, names = {}, defaultdict(int), defaultdict(float), {}
    for line in lines:
        m = LINE.match(line)
        if not m:
            a = ANY.search(line)
            if a:
                names.setdefault(a.group(1), a.group(2))
            continue
        t = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
        kind, pid, tid, name = m.group(4), m.group(5), m.group(6), m.group(7)
        names.setdefault(pid, name)
        if kind == "entry":
            pend[tid] = t
        elif tid in pend:
            n[pid] += 1; tot[pid] += max(0.0, t - pend.pop(tid))
    return n, tot, names


def report(b, f, secs):
    bn, bt, bnames = b
    fn, ft, fnames = f
    rows = []
    for p in fn:
        if p not in bnames:
            continue
        m = ft[p] / fn[p] * 1e3; bm = bt[p] / bn[p] * 1e3 if bn[p] else 0.0
        rows.append((ft[p], p, fnames.get(p, "?"), fn[p], m, bn[p], bm))
    rows.sort(reverse=True)
    print(f"{'pid':>8} {'process':16} {'flocks':>7} {'mean ms':>8} {'before':>7} {'mean ms':>8} {'total s':>8}")
    for tt, p, name, n, m, nb, bm in rows[:8]:
        print(f"{p:>8} {name[:16]:16} {n:>7} {m:>8.2f} {nb:>7} {bm:>8.3f} {tt:>8.2f}")
    hit = [r for r in rows if r[3] >= MIN_CALLS and r[4] >= MIN_MEAN_MS and r[4] >= MIN_RISE * max(r[6], 1e-3)]
    if hit:
        tt, p, name, n, m, nb, bm = hit[0]
        print(f"VERDICT: WORKERS QUEUE FOR A FILE LOCK: {name} (pid {p}) waited {tt:.1f} s in {n} flock calls in {secs:g} s, "
              f"{m:.1f} ms each ({bm:.2f} ms before, {nb} calls)")
    elif rows:
        tt, p, name, n, m, nb, bm = rows[0]
        print(f"VERDICT: NO FILE-LOCK QUEUE (most: {name} (pid {p}) {n} flock calls at {m:.2f} ms, {bm:.3f} ms before; the bars "
              f"are {MIN_CALLS} calls, {MIN_MEAN_MS:g} ms mean, x{MIN_RISE:g} the baseline)")
    else:
        print("VERDICT: NO FILE-LOCK QUEUE (no flock calls by a process seen in the baseline)")


def selftest():
    def pair(t, d, pid=10):
        h = f'{{ cpu_id = 0 }}, {{ pid = {pid}, tid = {pid}, procname = "svc" }}, {{ fd = 3, cmd = 2 }}'
        return [f"[00:00:{t:09.6f}] (+0.0) h syscall_entry_flock: {h}", f"[00:00:{t + d:09.6f}] (+0.0) h syscall_exit_flock: {h}"]
    base = [x for i in range(300) for x in pair(i * 0.05, 0.0002)]
    fault = [x for i in range(300) for x in pair(i * 0.05, 0.007)]
    import io, contextlib
    for f, want in ((fault, "WORKERS QUEUE FOR A FILE LOCK"), (base, "NO FILE-LOCK QUEUE")):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            report(read(base), read(f), 20)
        assert want in buf.getvalue(), buf.getvalue()
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit()
    if len(sys.argv) != 4:
        sys.exit("usage: flock_wait.py <baseline_slice> <fault_slice> <secs>")
    report(read(open(sys.argv[1], errors="replace")), read(open(sys.argv[2], errors="replace")), float(sys.argv[3]))
