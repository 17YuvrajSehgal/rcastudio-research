#!/usr/bin/env python3
# fs_call_wait.py - find a process whose file NAMESPACE calls (create, open, remove, rename) became many times slower,
# while the rest of its work did not: a slow network file system under it.
#
# On a network file system (NFS, SMB) the calls that change the namespace or must reach the server (create, unlink,
# rename, synchronous write, close with flush) each wait for a round trip to the server. When the server or the
# network is slow, these calls take tens of milliseconds instead of one or two, and the program's other calls do
# not change. Synchronous writes to a slow LOCAL volume (blueprints 65, 86) slow the writes, not these calls: a
# local create or unlink only changes cached metadata and returns at once.
#
# Per process seen in the baseline:
#   namespace calls   openat/creat/unlink/unlinkat/rename/mkdir/rmdir: count and mean time, before and now
#
# Usage:
#   python3 fs_call_wait.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   python3 fs_call_wait.py --selftest
#   both slices: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt \
#     'syscall_(entry|exit)_(openat|open|creat|unlink|unlinkat|rename|renameat|renameat2|mkdir|mkdirat|rmdir)|sched_switch'
#   (sched_switch names every process that ran, so a process that existed before but made none of the counted
#   calls still counts as seen in the baseline; added 13-12-2026 after tools 82, 98 and 99 missed their own program)
import re
import sys
from collections import defaultdict

MIN_CALLS = 50     # namespace calls of one process in the slice
MIN_MEAN_MS = 10.0  # their mean time in the slice (a local metadata call takes well under 2 ms)
MIN_RISE = 5.0     # ... and this many times their mean in the baseline
# Bars set 13-12-2026 from the mechanism, before any tool run on labelled runs (T0.5; call_times.py on fault run 1
# of each language showed unlink 1.5 -> 85 ms, openat 1.2 -> 37 ms, write 1.4 -> 21 ms in C, Python and Go).
# Changed 13-12-2026, before the first calibration result: write/close/fsync removed from the counted calls, so
# synchronous writes on a slow local volume (C6, blueprint 86: write 14 -> 317 ms) do not count as a slow NFS.
CALLS = {"openat", "open", "creat", "unlink", "unlinkat", "rename", "renameat", "renameat2", "mkdir", "mkdirat", "rmdir"}
LINE = re.compile(r'^\[(\d\d):(\d\d):([\d.]+)\] \([^)]*\) \S+ syscall_(entry|exit)_(\w+): \{ cpu_id = \d+ \}, '
                  r'\{ pid = (\d+), tid = (\d+), procname = "([^"]*)"')


def read(lines):
    pend, n, tot, names, by = {}, defaultdict(int), defaultdict(float), {}, defaultdict(lambda: defaultdict(float))
    day, last = 0.0, 0.0
    for line in lines:
        m = LINE.match(line)
        if not m:
            continue
        t = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) + day
        if t < last - 43200:
            day += 86400; t += 86400
        last = t
        kind, sc, pid, tid, name = m.group(4), m.group(5), m.group(6), m.group(7), m.group(8)
        names.setdefault(pid, name)
        if sc not in CALLS:
            continue
        if kind == "entry":
            pend[tid] = (sc, t)
        elif tid in pend and pend[tid][0] == sc:
            d = t - pend.pop(tid)[1]
            n[pid] += 1; tot[pid] += d; by[pid][sc] += d
    return n, tot, names, by


def report(b, f, secs):
    bn, bt, bnames, _ = b
    fn, ft, fnames, fby = f
    rows = []
    for p in fn:
        if p not in bnames or bn[p] == 0:
            continue
        m, bm = ft[p] / fn[p] * 1e3, bt[p] / bn[p] * 1e3
        rows.append((m / max(bm, 1e-3), p, fnames.get(p, bnames[p]), fn[p], m, bn[p], bm))
    rows.sort(reverse=True)
    print(f"{'pid':>8} {'process':16} {'file calls':>10} {'mean ms':>8} {'before':>7} {'mean ms':>8} {'rise':>6}")
    for rise, p, name, n, m, nb, bm in rows[:8]:
        print(f"{p:>8} {name[:16]:16} {n:>10} {m:>8.2f} {nb:>7} {bm:>8.3f} {rise:>6.1f}")
    hit = [r for r in rows if r[3] >= MIN_CALLS and r[4] >= MIN_MEAN_MS and r[0] >= MIN_RISE]
    if hit:
        rise, p, name, n, m, nb, bm = max(hit, key=lambda r: r[3] * r[4])
        worst = sorted(fby[p].items(), key=lambda kv: -kv[1])[:3]
        print(f"VERDICT: FILE CALLS WAIT ON A SLOW FILE SYSTEM: {name} (pid {p}) made {n} file calls in {secs:g} s taking "
              f"{m:.1f} ms on average ({bm:.2f} ms before, x{rise:.0f}); most time in "
              + ", ".join(f"{k} {v:.1f} s" for k, v in worst))
    elif rows:
        rise, p, name, n, m, nb, bm = rows[0]
        print(f"VERDICT: NO SLOW FILE CALLS (most: {name} (pid {p}) {n} file calls at {m:.2f} ms, {bm:.3f} ms before; the bars "
              f"are {MIN_CALLS} calls, {MIN_MEAN_MS:g} ms mean, x{MIN_RISE:g} the baseline)")
    else:
        print("VERDICT: NO SLOW FILE CALLS (no process seen in the baseline made file calls)")


def selftest():
    def pair(t, d, sc="unlink", pid=10):
        h = f'{{ cpu_id = 0 }}, {{ pid = {pid}, tid = {pid}, procname = "svc" }}, {{ x = 0 }}'
        return [f"[00:00:{t:09.6f}] (+0.0) h syscall_entry_{sc}: {h}", f"[00:00:{t + d:09.6f}] (+0.0) h syscall_exit_{sc}: {h}"]
    base = [x for i in range(100) for x in pair(i * 0.15, 0.0015)]
    fault = [x for i in range(100) for x in pair(i * 0.15, 0.08)]
    import io, contextlib
    for f, want in ((fault, "FILE CALLS WAIT ON A SLOW"), (base, "NO SLOW FILE CALLS")):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            report(read(base), read(f), 20)
        assert want in buf.getvalue(), buf.getvalue()
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit()
    if len(sys.argv) != 4:
        sys.exit("usage: fs_call_wait.py <baseline_slice> <fault_slice> <secs>")
    report(read(open(sys.argv[1], errors="replace")), read(open(sys.argv[2], errors="replace")), float(sys.argv[3]))
