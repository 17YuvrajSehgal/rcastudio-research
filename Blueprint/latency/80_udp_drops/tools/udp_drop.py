#!/usr/bin/env python3
# udp_drop.py - find UDP datagrams dropped at a receiving socket because its receive buffer is full.
#
# A UDP socket has a receive buffer (SO_RCVBUF, capped by net.core.rmem_max). When datagrams arrive faster than the
# program reads them and the buffer is full, the kernel drops each new datagram (udp_fail_queue_rcv_skb, rc -12)
# and counts a receive-buffer error. The sender gets no error and nothing is slow: data is simply missing.
#
# Per destination port (the receiving socket):
#   drops   udp_fail_queue_rcv_skb events, now and before, and the process running when they happened
#
# Usage:
#   python3 udp_drop.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   python3 udp_drop.py --selftest
#   both slices: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt 'udp_fail_queue_rcv_skb'
import re
import sys
from collections import Counter, defaultdict

MIN_DROPS = 20   # datagrams dropped at one port in the slice (one a second)
MAX_BASE = 2     # ... and at most this many before
# Bars set 13-12-2026 from the mechanism, before any tool run on labelled runs (T0.5; fault run 1 showed 239 to
# 37,506 drops per language at one port, 0 before).
LINE = re.compile(r'^\[[\d:.]+\] \([^)]*\) \S+ udp_fail_queue_rcv_skb: \{ cpu_id = \d+ \}, \{ pid = (\d+), tid = \d+, '
                  r'procname = "([^"]*)".*?\{ rc = (-?\d+), sport = (\d+), dport = (\d+)')


def read(lines):
    drops, who = Counter(), defaultdict(Counter)
    for line in lines:
        m = LINE.match(line)
        if m:
            pid, name, rc, sport, dport = m.groups()
            drops[dport] += 1; who[dport][f"{name} (pid {pid})"] += 1
    return drops, who


def report(b, f, secs):
    bd, _ = b
    fd, fwho = f
    rows = sorted(((n, port, bd[port]) for port, n in fd.items()), reverse=True)
    print(f"{'port':>6} {'drops':>8} {'before':>7}  running when dropped")
    for n, port, bn in rows[:8]:
        print(f"{port:>6} {n:>8} {bn:>7}  {fwho[port].most_common(1)[0][0]}")
    hit = [r for r in rows if r[0] >= MIN_DROPS and r[2] <= MAX_BASE]
    if hit:
        n, port, bn = hit[0]
        print(f"VERDICT: UDP DATAGRAMS ARE DROPPED AT A FULL SOCKET: {n} datagrams to port {port} dropped in {secs:g} s, "
              f"{n / secs:.0f} a second ({bn} before); the receive buffer is full (running: {fwho[port].most_common(1)[0][0]})")
    elif rows:
        n, port, bn = rows[0]
        print(f"VERDICT: NO UDP DROPS (most: port {port} {n} drops, {bn} before; the bars are {MIN_DROPS} in the slice and at "
              f"most {MAX_BASE} before)")
    else:
        print("VERDICT: NO UDP DROPS (no datagram dropped at a socket)")


def selftest():
    def ev(t, port=9102):
        return (f'[00:00:{t:09.6f}] (+0.0) h udp_fail_queue_rcv_skb: {{ cpu_id = 0 }}, {{ pid = 10, tid = 11, '
                f'procname = "svc" }}, {{ rc = -12, sport = 3000, dport = {port}, family = 2 }}')
    fault = [ev(i * 0.05) for i in range(100)]
    import io, contextlib
    for f, want in ((fault, "UDP DATAGRAMS ARE DROPPED"), ([], "NO UDP DROPS")):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            report(read([]), read(f), 20)
        assert want in buf.getvalue(), buf.getvalue()
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit()
    if len(sys.argv) != 4:
        sys.exit("usage: udp_drop.py <baseline_slice> <fault_slice> <secs>")
    report(read(open(sys.argv[1], errors="replace")), read(open(sys.argv[2], errors="replace")), float(sys.argv[3]))
