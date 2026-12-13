#!/usr/bin/env python3
# audit_load.py - find the kernel audit subsystem working on a large share of all system calls: an audit rule so
# broad that every call is logged.
#
# The Linux audit system checks each system call against its rules. A rule that matches very often (all calls of a
# user, every file access) makes the kernel build a record for each match, the kernel thread kauditd send it, and
# the audit daemon (auditd) read and write it. Every matched call costs more, on every program, and the audit
# threads become some of the busiest on the host. The programs themselves change little.
#
# For the host, in both slices:
#   audit activity   events of the kernel audit thread (kauditd) and the audit daemon (auditd), and their CPU time
#
# Usage:
#   python3 audit_load.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   python3 audit_load.py --selftest
#   both slices: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt 'sched_switch|sched_stat_runtime|syscall_entry_(read|recvfrom|write)'
import re
import sys
from collections import Counter

AUDIT = ("kauditd", "auditd")
MIN_EVENTS = 100000    # events of the audit threads in the slice
MIN_RISE = 20.0        # ... this many times before
# Bars set 13-12-2026 from the mechanism, before any tool run on labelled runs (T0.5; probe.py on fault run 1 showed
# kauditd 0 -> 1.7 million and auditd 0 -> 5.1 million events in 20 s).
LINE = re.compile(r'^\[[\d:.]+\] \([^)]*\) \S+ (\w+): \{ cpu_id = \d+ \}, \{ pid = \d+, tid = \d+, procname = "([^"]*)"')
RUNTIME = re.compile(r'sched_stat_runtime: .*?runtime = (\d+)')


def read(lines):
    ev, cpu = Counter(), Counter()
    for line in lines:
        m = LINE.match(line)
        if not m or m.group(2) not in AUDIT:
            continue
        ev[m.group(2)] += 1
        if m.group(1) == "sched_stat_runtime":
            r = RUNTIME.search(line)
            if r:
                cpu[m.group(2)] += int(r.group(1))
    return ev, cpu


def report(b, f, secs):
    (be, bc), (fe, fc) = b, f
    print(f"{'thread':10} {'events':>9} {'cpu s':>7} {'before':>9} {'cpu s':>7}")
    for t in AUDIT:
        print(f"{t:10} {fe[t]:>9} {fc[t] / 1e9:>7.2f} {be[t]:>9} {bc[t] / 1e9:>7.2f}")
    n, bn = sum(fe.values()), sum(be.values())
    if n >= MIN_EVENTS and n >= MIN_RISE * max(bn, 1):
        print(f"VERDICT: THE AUDIT SYSTEM LOGS A LARGE SHARE OF ALL CALLS: kauditd and auditd made {n} events in {secs:g} s "
              f"({bn} before), {(fc['kauditd'] + fc['auditd']) / 1e9:.1f} CPU seconds; a broad audit rule matches most "
              f"system calls")
    else:
        print(f"VERDICT: NO AUDIT LOAD (audit threads {n} events, {bn} before; the bars are {MIN_EVENTS} and x{MIN_RISE:g})")


def selftest():
    def e(i, name):
        return f'[00:00:{i * 1e-4:09.6f}] (+0.0) h sched_switch: {{ cpu_id = 0 }}, {{ pid = 5, tid = 5, procname = "{name}" }}, {{ x = 1 }}'
    fault = [e(i, "kauditd") for i in range(120000)]
    import io, contextlib
    for f, want in ((fault, "THE AUDIT SYSTEM LOGS"), ([e(1, "svc")], "NO AUDIT LOAD")):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            report(read([e(1, "svc")]), read(f), 20)
        assert want in buf.getvalue(), buf.getvalue()
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit()
    if len(sys.argv) != 4:
        sys.exit("usage: audit_load.py <baseline_slice> <fault_slice> <secs>")
    report(read(open(sys.argv[1], errors="replace")), read(open(sys.argv[2], errors="replace")), float(sys.argv[3]))
