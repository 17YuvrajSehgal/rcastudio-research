#!/usr/bin/env python3
# sync_write_wait.py - find a process whose writes became many times slower while its file namespace calls did not:
# synchronous writes (a log written with O_SYNC, or write + fsync) on a slow volume, on the request path.
#
# A buffered write only copies into the page cache and returns at once. A SYNCHRONOUS write (O_SYNC/O_DSYNC, or
# write followed by fsync) returns only after the device has the data, so each one pays the device's time. When the
# volume under such a log is slow, every request that logs waits that long, and the program's work falls although
# its CPU, locks and network are fine. A slow NETWORK file system (blueprint 87) slows creates and removes too; this
# one slows the writes only.
#
# Per process seen in the baseline:
#   writes      write-type and fsync-type calls: count and mean time, now and before
#   namespace   openat/creat/unlink/rename/mkdir calls: mean time now and before (must not be slow)
#
# Usage:
#   python3 sync_write_wait.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   python3 sync_write_wait.py --selftest
#   both slices: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt \
#     'syscall_(entry|exit)_(write|pwrite64|writev|fsync|fdatasync|openat|open|creat|unlink|unlinkat|rename|renameat|renameat2|mkdir|mkdirat)|sched_switch'
#   (sched_switch names every process that ran, so a process that existed before but made none of the counted
#   calls still counts as seen in the baseline; added 13-12-2026 after tools 82, 98 and 99 missed their own program)
import re
import sys
from collections import defaultdict

MIN_CALLS = 20        # write-type calls of one process in the slice
MIN_MEAN_MS = 20.0    # their mean time in the slice (one device round trip on a healthy disk is a few ms)
MIN_RISE = 5.0        # ... and this many times the mean before
MAX_NS_MEAN_MS = 5.0  # namespace calls, if any, stay under this mean (else: a slow network file system, blueprint 87)
# Bars set 13-12-2026 from the mechanism, before any tool run on labelled runs (T0.5; call_times.py on fault run 1
# showed write 14 -> 317 ms in C, 13 -> 120 ms in Python, 1.2 -> 23 ms in Go; the device-mapper delay sits above
# the block request layer, so block request times do not show it).
WRITES = {"write", "pwrite64", "writev", "fsync", "fdatasync"}
NS = {"openat", "open", "creat", "unlink", "unlinkat", "rename", "renameat", "renameat2", "mkdir", "mkdirat"}
LINE = re.compile(r'^\[(\d\d):(\d\d):([\d.]+)\] \([^)]*\) \S+ syscall_(entry|exit)_(\w+): \{ cpu_id = \d+ \}, '
                  r'\{ pid = (\d+), tid = (\d+), procname = "([^"]*)"')


def read(lines):
    pend, names = {}, {}
    w = defaultdict(lambda: [0, 0.0]); ns = defaultdict(lambda: [0, 0.0])
    for line in lines:
        m = LINE.match(line)
        if not m:
            continue
        t = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
        kind, sc, pid, tid, name = m.group(4), m.group(5), m.group(6), m.group(7), m.group(8)
        names.setdefault(pid, name)
        if sc not in WRITES and sc not in NS:
            continue
        if kind == "entry":
            pend[tid] = (sc, t)
        elif tid in pend and pend[tid][0] == sc:
            d = max(0.0, t - pend.pop(tid)[1]); acc = (w if sc in WRITES else ns)[pid]
            acc[0] += 1; acc[1] += d
    return w, ns, names


def mean(a):
    return a[1] / a[0] * 1e3 if a[0] else 0.0


def report(b, f, secs):
    bw, bns, bnames = b
    fw, fns, fnames = f
    rows = []
    for p, a in fw.items():
        if p not in bnames or bw[p][0] == 0:
            continue
        rows.append((a[1], p, fnames.get(p, "?"), a[0], mean(a), bw[p][0], mean(bw[p]), fns[p][0], mean(fns[p])))
    rows.sort(reverse=True)
    print(f"{'pid':>8} {'process':16} {'writes':>7} {'mean ms':>8} {'before':>7} {'mean ms':>8} {'ns calls':>8} {'ns mean ms':>10}")
    for tt, p, name, n, m, nb, bm, nn, nm in rows[:8]:
        print(f"{p:>8} {name[:16]:16} {n:>7} {m:>8.2f} {nb:>7} {bm:>8.3f} {nn:>8} {nm:>10.2f}")
    hit = [r for r in rows if r[3] >= MIN_CALLS and r[4] >= MIN_MEAN_MS and r[4] >= MIN_RISE * max(r[6], 1e-3)
           and r[8] <= MAX_NS_MEAN_MS]
    if hit:
        tt, p, name, n, m, nb, bm, nn, nm = hit[0]
        print(f"VERDICT: SYNCHRONOUS WRITES WAIT ON A SLOW VOLUME: {name} (pid {p}) spent {tt:.1f} s in {n} writes in {secs:g} s, "
              f"{m:.1f} ms each ({bm:.2f} ms before); its {nn} create/remove calls took {nm:.2f} ms (not slow)")
    elif rows:
        tt, p, name, n, m, nb, bm, nn, nm = rows[0]
        print(f"VERDICT: NO SLOW SYNCHRONOUS WRITES (most: {name} (pid {p}) {n} writes at {m:.2f} ms, {bm:.3f} ms before, "
              f"namespace calls {nm:.2f} ms; the bars are {MIN_CALLS} writes, {MIN_MEAN_MS:g} ms mean, x{MIN_RISE:g} the baseline, "
              f"namespace calls under {MAX_NS_MEAN_MS:g} ms)")
    else:
        print("VERDICT: NO SLOW SYNCHRONOUS WRITES (no writes by a process seen in the baseline)")


def selftest():
    def pair(t, d, sc="write", pid=10):
        h = f'{{ cpu_id = 0 }}, {{ pid = {pid}, tid = {pid}, procname = "svc" }}, {{ fd = 3 }}'
        return [f"[00:00:{t:09.6f}] (+0.0) h syscall_entry_{sc}: {h}", f"[00:00:{t + d:09.6f}] (+0.0) h syscall_exit_{sc}: {h}"]
    base = [x for i in range(100) for x in pair(i * 0.15, 0.014)]
    fault = [x for i in range(100) for x in pair(i * 0.15, 0.3)]
    nfs = fault + [x for i in range(50) for x in pair(i * 0.3, 0.08, "unlink")]
    import io, contextlib
    for f, want in ((fault, "SYNCHRONOUS WRITES WAIT"), (base, "NO SLOW SYNCHRONOUS"), (nfs, "NO SLOW SYNCHRONOUS")):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            report(read(base), read(f), 20)
        assert want in buf.getvalue(), buf.getvalue()
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit()
    if len(sys.argv) != 4:
        sys.exit("usage: sync_write_wait.py <baseline_slice> <fault_slice> <secs>")
    report(read(open(sys.argv[1], errors="replace")), read(open(sys.argv[2], errors="replace")), float(sys.argv[3]))
