#!/usr/bin/env python3
# accept_herd.py - find a group of processes woken together for every new connection (accept thundering herd).
#
# When many processes wait on one listening socket (pre-forked workers with epoll, without EPOLLEXCLUSIVE), the
# kernel wakes ALL of them for each new connection. One wins the accept; the others get EAGAIN (-11) and go back to
# waiting. The work is the same, but every connection costs many wake-ups and failed accepts.
#
# Per process NAME (the workers are separate processes with one name), seen in the baseline:
#   accepts ok      accept/accept4 returning a descriptor
#   accepts failed  accept/accept4 returning -11 (EAGAIN), and how many distinct processes failed
# The herd: failed accepts per successful one, now and before.
#
# Usage:
#   python3 accept_herd.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   python3 accept_herd.py --selftest
#   both slices: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt 'syscall_exit_(accept|accept4)'
import re
import sys
from collections import Counter, defaultdict

MIN_FAILED = 200     # failed accepts of one process name in the slice (10 a second)
MIN_RATIO = 1.0      # failed accepts per successful accept in the slice (a lone worker fails rarely)
MAX_BASE_RATIO = 0.25  # ... and at most this before: a group that always races is not a change
# Bars set 13-12-2026 from the mechanism, before any labelled run was tested (T0.5; the first look of one C run
# showed accept -11 210 -> 15,876 against about 8,000 successful accepts each slice).
LINE = re.compile(r'^\[[\d:.]+\] \([^)]*\) \S+ syscall_exit_(accept4?): \{ cpu_id = \d+ \}, \{ pid = (\d+), tid = \d+, '
                  r'procname = "([^"]*)".*?\{ ret = (-?\d+)')


def read(lines):
    ok, bad, pids = Counter(), Counter(), defaultdict(set)
    for line in lines:
        m = LINE.match(line)
        if not m:
            continue
        _, pid, name, ret = m.groups()
        if int(ret) >= 0:
            ok[name] += 1
        elif ret == "-11":
            bad[name] += 1; pids[name].add(pid)
    return ok, bad, pids


def report(b, f, secs):
    bok, bbad, _ = b
    fok, fbad, fpids = f
    rows = []
    for name in fbad:
        if name not in bok and name not in bbad:     # not accepting before: a new group is not a change
            continue
        ratio = fbad[name] / max(fok[name], 1); bratio = bbad[name] / max(bok[name], 1)
        rows.append((fbad[name], name, fok[name], ratio, bbad[name], bok[name], bratio, len(fpids[name])))
    rows.sort(reverse=True)
    print(f"{'process':16} {'failed':>8} {'ok':>8} {'failed/ok':>9} {'before failed':>13} {'ok':>8} {'ratio':>6} {'procs':>5}")
    for n, name, ok, r, bn, bo, br, np in rows[:8]:
        print(f"{name[:16]:16} {n:>8} {ok:>8} {r:>9.2f} {bn:>13} {bo:>8} {br:>6.2f} {np:>5}")
    hit = [x for x in rows if x[0] >= MIN_FAILED and x[3] >= MIN_RATIO and x[6] <= MAX_BASE_RATIO]
    if hit:
        n, name, ok, r, bn, bo, br, np = hit[0]
        print(f"VERDICT: AN ACCEPT HERD: {np} {name} processes failed {n} accepts with EAGAIN in {secs:g} s, {r:.1f} per "
              f"connection taken ({ok} taken); before {br:.2f} per connection ({bn} failed, {bo} taken)")
    elif rows:
        n, name, ok, r, bn, bo, br, np = rows[0]
        print(f"VERDICT: NO ACCEPT HERD (most: {name} {n} failed accepts, {r:.2f} per connection, {br:.2f} before; the bars "
              f"are {MIN_FAILED} failed, {MIN_RATIO} per connection, at most {MAX_BASE_RATIO} before)")
    else:
        print("VERDICT: NO ACCEPT HERD (no failed accepts by a process seen in the baseline)")


def selftest():
    def ex(t, ret, pid, name="w"):
        return (f'[00:00:{t:09.6f}] (+0.0) h syscall_exit_accept4: {{ cpu_id = 0 }}, {{ pid = {pid}, tid = {pid}, '
                f'procname = "{name}" }}, {{ ret = {ret}, upeer_sockaddr = 0 }}')
    base = [ex(i * 0.01, 5, 10 + i % 4) for i in range(400)] + [ex(i * 0.1, -11, 11) for i in range(10)]
    fault = base + [ex(i * 0.01, -11, 10 + i % 30) for i in range(1200)]
    import io, contextlib
    for f, want in ((fault, "AN ACCEPT HERD"), (base, "NO ACCEPT HERD")):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            report(read(base), read(f), 20)
        assert want in buf.getvalue(), buf.getvalue()
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit()
    if len(sys.argv) != 4:
        sys.exit("usage: accept_herd.py <baseline_slice> <fault_slice> <secs>")
    report(read(open(sys.argv[1], errors="replace")), read(open(sys.argv[2], errors="replace")), float(sys.argv[3]))
