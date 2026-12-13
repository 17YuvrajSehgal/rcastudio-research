#!/usr/bin/env python3
# killed_by.py - find a program that is killed again and again by ANOTHER process (a fatal signal sent with kill),
# and restarted.
#
# A process ends when it gets a fatal signal it does not handle. Who sent it matters: a signal SENT by another
# process (kill, pkill, a watchdog, an OOM-protection script, a too-eager health check) carries code SI_USER (0) or
# SI_TKILL (-6) and names the sender; a signal raised by the kernel for the process's own fault (a segfault, an
# abort; blueprint 92) carries a positive code and the process is its own "sender". A supervisor that restarts the
# program turns repeated kills into a restart loop.
#
# For the slice:
#   kills     signal_generate of a fatal signal (SIGKILL 9, SIGTERM 15, SIGINT 2, SIGQUIT 3, SIGHUP 1) with code 0
#             or -6, sent by another process, per target name and sender name, now and before
#
# Usage:
#   python3 killed_by.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   python3 killed_by.py --selftest
#   both slices: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt 'signal_generate|sched_process_exec'
import re
import sys
from collections import Counter

MIN_KILLS = 5      # kills of one program name by other processes in the slice (one every 4 s)
MAX_BASE = 1       # ... and at most this many before
# Bars set 13-12-2026 from the mechanism, before any tool run on labelled runs (T0.5; probe.py on fault run 1 showed
# 19 SIGKILLs bash -> crashloop_c with code 0 in 20 s, none before).
# Rule history:
#   13-12-2026, calibration on the 419 new runs: disk_read_errors__controlled-go__default__fault__r1 fired on sshd
#   ending its own session children (6 kills, sender and target both sshd). A program signalling its own processes
#   (the same name) is lifecycle work, not something killing it: senders with the target's name are not counted.
FATAL = {"1", "2", "3", "9", "15"}
LINE = re.compile(r'^\[[\d:.]+\] \([^)]*\) \S+ signal_generate: \{ cpu_id = \d+ \}, \{ pid = (\d+), tid = \d+, '
                  r'procname = "([^"]*)".*?\{ sig = (\d+), errno = -?\d+, code = (-?\d+), comm = "([^"]*)", pid = (\d+)')
EXEC = re.compile(r'^\[[\d:.]+\] \([^)]*\) \S+ sched_process_exec: \{ cpu_id = \d+ \}, \{ pid = \d+, tid = \d+, procname = "([^"]*)"')


def read(lines):
    kills, senders, execs = Counter(), Counter(), Counter()
    for line in lines:
        m = LINE.match(line)
        if m:
            spid, sname, sig, code, tname, tpid = m.groups()
            if sig in FATAL and code in ("0", "-6") and spid != tpid and sname != tname:
                kills[tname] += 1; senders[(tname, sname)] += 1
            continue
        e = EXEC.match(line)
        if e:
            execs[e.group(1)] += 1
    return kills, senders, execs


def report(b, f, secs):
    bk, _, _ = b
    fk, fs, fe = f
    rows = sorted(((n, t, bk[t]) for t, n in fk.items()), reverse=True)
    print(f"{'target':16} {'kills':>6} {'before':>7}  top sender")
    for n, t, bn in rows[:8]:
        s = max((k for k in fs if k[0] == t), key=lambda k: fs[k])
        print(f"{t[:16]:16} {n:>6} {bn:>7}  {s[1]} ({fs[s]})")
    hit = [r for r in rows if r[0] >= MIN_KILLS and r[2] <= MAX_BASE]
    if hit:
        n, t, bn = hit[0]
        s = max((k for k in fs if k[0] == t), key=lambda k: fs[k])
        print(f"VERDICT: A PROGRAM IS KILLED BY ANOTHER PROCESS: {t} got {n} fatal signals in {secs:g} s ({bn} before), sent by "
              f"{s[1]} ({fs[s]} of them); {t} was started {fe[t]} times in the slice")
    elif rows:
        n, t, bn = rows[0]
        print(f"VERDICT: NO PROGRAM KILLED BY ANOTHER PROCESS (most: {t} {n} kills, {bn} before; the bars are {MIN_KILLS} in the "
              f"slice and at most {MAX_BASE} before)")
    else:
        print("VERDICT: NO PROGRAM KILLED BY ANOTHER PROCESS (no fatal signal sent by one process to another)")


def selftest():
    def sg(i, sig=9, code=0, spid=20, tpid=30):
        return (f'[00:00:{i:09.6f}] (+0.0) h signal_generate: {{ cpu_id = 0 }}, {{ pid = {spid}, tid = {spid}, procname = "bash" }}, '
                f'{{ sig = {sig}, errno = 0, code = {code}, comm = "worker", pid = {tpid}, group = 1, result = 0 }}')
    fault = [sg(i) for i in range(10)]
    crash = [sg(i, 11, 1, 30, 30) for i in range(10)]
    import io, contextlib
    for f, want in ((fault, "KILLED BY ANOTHER PROCESS:"), ([], "NO PROGRAM KILLED"), (crash, "NO PROGRAM KILLED")):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            report(read([]), read(f), 20)
        assert want in buf.getvalue(), buf.getvalue()
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit()
    if len(sys.argv) != 4:
        sys.exit("usage: killed_by.py <baseline_slice> <fault_slice> <secs>")
    report(read(open(sys.argv[1], errors="replace")), read(open(sys.argv[2], errors="replace")), float(sys.argv[3]))
