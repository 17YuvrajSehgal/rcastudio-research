#!/usr/bin/env python3
# wait_timeouts.py - find a client whose waits for answers keep ending by TIMEOUT, at one short timeout value: its
# timeout is shorter than the time the other side needs to answer.
#
# A client that sends a request and waits for the answer with a timeout (poll/select on the socket, or a socket
# receive timeout, which the kernel implements the same way) gives up when the timeout passes. If the timeout is
# shorter than the service's normal answer time, nearly every wait ends at the timeout: the wait call returns 0
# ("nothing ready") after exactly that long, the client drops the connection, and the work is lost although the
# service is healthy. Seen from the kernel: wait calls with one fixed, short timeout returning 0 at a high rate.
# Not seen: runtimes that keep their deadlines in user-space timers inside an event loop (Go, Node.js): their waits
# end by timeout all the time, fault or not, so this tool cannot tell (a measured limit, T0.5).
#
# Per thread of a process seen in the baseline:
#   timed out   poll/ppoll/select/pselect6 calls with a timeout above 0 and up to MAX_TIMEOUT_MS that returned 0, by
#               timeout value, now and before
#
# Usage:
#   python3 wait_timeouts.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   python3 wait_timeouts.py --selftest
#   both slices: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt 'syscall_(entry|exit)_(poll|ppoll|select|pselect6)\b|sched_switch'
#   (sched_switch names every process that ran, so a process that existed before but made none of the counted
#   calls still counts as seen in the baseline; added 13-12-2026 after tools 82, 98 and 99 missed their own program)
import re
import sys
from collections import Counter

MIN_TIMEOUTS = 1000     # waits of one thread that ended by timeout in the slice (50 a second)
MIN_SAME = 0.9          # ... at least this share at one timeout value (one configured timeout)
MAX_TIMEOUT_MS = 1000   # only short timeouts count (longer ones are idle loops, not request waits)
MIN_RISE = 20.0         # ... this many times the process's timed-out waits before
# Bars set 13-12-2026 from the mechanism, before any tool run on labelled runs (T0.5; on fault run 1 the C, Java and
# Python clients' poll with a 5 ms timeout returned 0 about 8,000 times in 20 s, never before).
LINE = re.compile(r'^\[[\d:.]+\] \([^)]*\) \S+ syscall_(entry|exit)_(poll|ppoll|select|pselect6): \{ cpu_id = \d+ \}, '
                  r'\{ pid = (\d+), tid = (\d+), procname = "([^"]*)".*?\{ (.*) \}\s*$')
TMO = re.compile(r'timeout_msecs = (-?\d+)')
TSP = re.compile(r'tsp = (\d+)')
ANY = re.compile(r'\{ pid = (\d+), tid = \d+, procname = "([^"]*)"')


def read(lines):
    pend, out, pidc, owner, names = {}, Counter(), Counter(), {}, {}
    for line in lines:
        m = LINE.match(line)
        if not m:
            a = ANY.search(line)
            if a:
                names.setdefault(a.group(1), a.group(2))
            continue
        kind, sc, pid, tid, name, args = m.groups()
        names.setdefault(pid, name); names[tid] = name; owner[tid] = pid
        if kind == "entry":
            t = TMO.search(args)
            pend[tid] = int(t.group(1)) if t else None     # ppoll/select carry a pointer: value unknown
        elif tid in pend:
            to = pend.pop(tid); r = re.search(r'ret = (-?\d+)', args)
            if r and r.group(1) == "0" and (to is None or 0 < to <= MAX_TIMEOUT_MS):
                out[(tid, to)] += 1; pidc[pid] += 1
    return out, pidc, owner, names


def report(b, f, secs):
    _, bp, _, bnames = b
    fo, fp, fown, fnames = f
    per_tid = Counter()
    for (tid, to), n in fo.items():
        per_tid[tid] += n
    rows = []
    for tid, n in per_tid.items():
        pid = fown[tid]
        if pid not in bnames:
            continue
        to, k = max(((to, c) for (t, to), c in fo.items() if t == tid), key=lambda x: x[1])
        rows.append((n, tid, pid, fnames[tid], fnames.get(pid, "?"), to, k / n, bp[pid]))
    rows.sort(reverse=True)
    print(f"{'tid':>8} {'thread':16} {'process':16} {'timed out':>9} {'timeout ms':>10} {'same':>5} {'proc before':>11}")
    for n, tid, pid, tn, pn, to, same, bn in rows[:8]:
        print(f"{tid:>8} {tn[:16]:16} {pn[:16]:16} {n:>9} {str(to):>10} {same:>5.0%} {bn:>11}")
    hit = [r for r in rows if r[0] >= MIN_TIMEOUTS and r[6] >= MIN_SAME and r[0] >= MIN_RISE * max(r[7], 1)]
    if hit:
        n, tid, pid, tn, pn, to, same, bn = hit[0]
        tos = f"{to} ms" if to is not None else "one value"
        print(f"VERDICT: A CLIENT'S WAITS END BY TIMEOUT: thread {tn} of {pn} (pid {pid}) gave up waiting {n} times in {secs:g} s, "
              f"{same:.0%} of them at a {tos} timeout ({bn} before): its timeout is shorter than the answer time")
    elif rows:
        n, tid, pid, tn, pn, to, same, bn = rows[0]
        print(f"VERDICT: NO TIMEOUT STORM (most: {tn} of {pn} {n} timed-out waits at {to} ms, {same:.0%} the same, {bn} before; "
              f"the bars are {MIN_TIMEOUTS} in the slice, {MIN_SAME:.0%} at one value up to {MAX_TIMEOUT_MS} ms, x{MIN_RISE:g})")
    else:
        print("VERDICT: NO TIMEOUT STORM (no short wait timed out in a process seen in the baseline)")


def selftest():
    def w(i, to=5, ret=0, tid=11):
        h = f'{{ cpu_id = 0 }}, {{ pid = 10, tid = {tid}, procname = "client" }}'
        return [f'[00:00:{i * 0.002:09.6f}] (+0.0) h syscall_entry_poll: {h}, {{ ufds = 1, nfds = 1, timeout_msecs = {to} }}',
                f'[00:00:{i * 0.002 + 0.005:09.6f}] (+0.0) h syscall_exit_poll: {h}, {{ ret = {ret}, ufds = 1 }}']
    base = [x for i in range(2000) for x in w(i, ret=1)]
    fault = [x for i in range(2000) for x in w(i)]
    import io, contextlib
    for f, want in ((fault, "A CLIENT'S WAITS END BY TIMEOUT"), (base, "NO TIMEOUT STORM")):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            report(read(base), read(f), 20)
        assert want in buf.getvalue(), buf.getvalue()
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit()
    if len(sys.argv) != 4:
        sys.exit("usage: wait_timeouts.py <baseline_slice> <fault_slice> <secs>")
    report(read(open(sys.argv[1], errors="replace")), read(open(sys.argv[2], errors="replace")), float(sys.argv[3]))
