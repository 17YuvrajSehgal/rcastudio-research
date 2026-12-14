#!/usr/bin/env python3
# call_bursts.py - find a process whose calls to a backend come in sudden repeated bursts, after a cache in front of
# that backend is emptied all at once (a cache stampede).
#
# A cache in front of a slow backend keeps the backend quiet: hits are answered locally. When many entries expire
# or the cache is flushed AT THE SAME TIME, every request misses together and goes to the backend at once: a burst
# of hundreds of calls in a second, then quiet again as the cache refills. If it happens again and again (a short
# common expiry, a periodic flush), the backend sees repeated bursts and the answer times rise inside each one.
#
# Per process seen in the baseline:
#   backend calls   connect + sendto + write calls per second, in both slices
#   bursts          seconds of the suspect slice with at least MIN_BURST calls and at least BURST_X times the median
#
# Usage:
#   python3 call_bursts.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   python3 call_bursts.py --selftest
#   both slices: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt 'syscall_entry_(connect|sendto|write)|sched_switch'
import re
import sys
from collections import Counter, defaultdict

MIN_BURST = 100     # calls in one second to count it as a burst
BURST_X = 3.0       # ... and at least this many times the process's median per-second rate in the slice
MIN_BURSTS = 3      # bursts in the slice (repeated, not one cold start)
MAX_BASE_PEAK_SHARE = 0.2   # the busiest baseline second is at most this share of the slice's biggest burst
# Bars set 13-12-2026 from the mechanism, before any tool run on labelled runs (T0.5; fault run 1 showed the
# program's backend calls per second 358 124 24 8 360 120 32 6 ... in the slice, none before).
# Rule history (13-12-2026, calibration on the 419 new runs):
#   - c r3 and python r2, r3 missed: the bursts' tails (120, 24, 8 a second after each burst) raise the slice's median,
#     so real stampedes peaked at x5-x9 the median: BURST_X 10 -> 3 (steady traffic peaks at about x1).
#   - go r1-r3 missed: Go writes its backend requests with write(), not sendto(): write counted too.
#   - the write change made crash_signal go r1-r3 fire on python3 printing a crash's traceback to stdout/stderr
#     (writes to fd 1 and 2, bursts of 300/s): writes to fd 0-2 are not backend calls and are not counted.
#   - 14-12-2026, sweep of all 1498 runs: 23 other runs fired, all on host infrastructure - the DNS resolver
#     (systemd-resolve, bursts when the applications look up names together) and the container runtime
#     (containerd-shim, connection (a Train Ticket pool helper excepted, 1 run)). They relay their clients' bursts;
#     the stampede is diagnosed in the application that holds the cache: HOST processes are not counted.
HOST = ("systemd", "containerd", "dockerd", "snapd", "kubelet", "google_", "sshd", "rsyslog")
LINE = re.compile(r'^\[(\d\d):(\d\d):(\d\d)[\d.]*\] \([^)]*\) \S+ syscall_entry_(connect|sendto|write): \{ cpu_id = \d+ \}, '
                  r'\{ pid = (\d+), tid = \d+, procname = "([^"]*)"')
FD = re.compile(r'\{ fd = (\d+)')
ANY = re.compile(r'\{ pid = (\d+), tid = \d+, procname = "([^"]*)"')


def read(lines):
    per, names = defaultdict(Counter), {}
    for line in lines:
        m = LINE.match(line)
        if m:
            if m.group(6).startswith(HOST):
                continue
            if m.group(4) == "write":
                fd = FD.search(line)
                if not fd or int(fd.group(1)) <= 2:      # stdout/stderr: printing, not a backend call
                    continue
            sec = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3))
            per[m.group(5)][sec] += 1; names[m.group(5)] = m.group(6)
            continue
        a = ANY.search(line)
        if a:
            names.setdefault(a.group(1), a.group(2))
    return per, names


def series(c, secs):
    if not c:
        return []
    s0 = min(c)
    return [c.get(s0 + i, 0) for i in range(int(secs))]


def report(b, f, secs):
    bper, bnames = b
    fper, fnames = f
    rows = []
    for p, c in fper.items():
        if p not in bnames:
            continue
        v = series(c, secs); med = sorted(v)[len(v) // 2] if v else 0
        bursts = [x for x in v if x >= MIN_BURST and x >= BURST_X * max(med, 1)]
        bpeak = max(bper[p].values()) if bper.get(p) else 0
        rows.append((len(bursts), p, fnames.get(p, "?"), max(v) if v else 0, med, bpeak, v))
    rows.sort(key=lambda r: (r[0], r[3]), reverse=True)
    print(f"{'pid':>8} {'process':16} {'bursts':>6} {'peak/s':>7} {'median/s':>8} {'base peak/s':>11}  per second")
    for k, p, name, peak, med, bpeak, v in rows[:6]:
        print(f"{p:>8} {name[:16]:16} {k:>6} {peak:>7} {med:>8} {bpeak:>11}  {' '.join(map(str, v[:20]))}")
    hit = [r for r in rows if r[0] >= MIN_BURSTS and r[5] <= MAX_BASE_PEAK_SHARE * r[3]]
    if hit:
        k, p, name, peak, med, bpeak, v = hit[0]
        print(f"VERDICT: BACKEND CALLS COME IN STAMPEDES: {name} (pid {p}) sent {k} bursts in {secs:g} s, up to {peak} calls in "
              f"a second against a median of {med}; before, at most {bpeak} a second")
    elif rows:
        k, p, name, peak, med, bpeak, v = rows[0]
        print(f"VERDICT: NO CALL BURSTS (most: {name} (pid {p}) {k} bursts, peak {peak}/s, median {med}/s, baseline peak {bpeak}/s; "
              f"the bars are {MIN_BURSTS} bursts of {MIN_BURST}+ calls and x{BURST_X:g} the median, baseline peak under "
              f"{MAX_BASE_PEAK_SHARE:.0%} of the burst)")
    else:
        print("VERDICT: NO CALL BURSTS (no backend calls by a process seen in the baseline)")


def selftest():
    def c(sec, pid=10):
        return (f'[00:00:{sec:02d}.500000] (+0.0) h syscall_entry_sendto: {{ cpu_id = 0 }}, {{ pid = {pid}, tid = {pid}, '
                f'procname = "svc" }}, {{ fd = 3 }}')
    other = '[00:00:01.000000] (+0.0) h sched_switch: { cpu_id = 0 }, { pid = 10, tid = 10, procname = "svc" }, { x = 1 }'
    fault = [c(s) for s in range(20) for _ in range(300 if s % 5 == 0 else 5)]
    steady = [c(s) for s in range(20) for _ in range(50)]
    import io, contextlib
    for f, want in ((fault, "BACKEND CALLS COME IN STAMPEDES"), (steady, "NO CALL BURSTS")):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            report(read([other]), read(f), 20)
        assert want in buf.getvalue(), buf.getvalue()
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit()
    if len(sys.argv) != 4:
        sys.exit("usage: call_bursts.py <baseline_slice> <fault_slice> <secs>")
    report(read(open(sys.argv[1], errors="replace")), read(open(sys.argv[2], errors="replace")), float(sys.argv[3]))
