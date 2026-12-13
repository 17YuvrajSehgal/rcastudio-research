#!/usr/bin/env python3
# crash_sig.py - find a program that crashes again and again on a fatal signal raised by its OWN fault (a segfault,
# an abort, a bus or arithmetic error), and is restarted.
#
# When a process touches memory it may not (SIGSEGV 11), aborts on a failed check (SIGABRT 6), or hits a bus or
# arithmetic error (SIGBUS 7, SIGFPE 8, SIGILL 4), the KERNEL raises the signal for the process itself: the sender
# and the target are the same process, and the code says why (positive, e.g. SEGV_MAPERR 1). A signal SENT by
# another process (blueprint 91) has code 0 or -6 and another sender. A supervisor that restarts the program turns
# repeated crashes into a restart loop.
#
# For the slice:
#   crashes   signal_generate of SIGSEGV/SIGABRT/SIGBUS/SIGFPE/SIGILL where the target is the sending process
#             (or the code is positive), per program name, now and before
#
# Usage:
#   python3 crash_sig.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   python3 crash_sig.py --selftest
#   both slices: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt 'signal_generate|sched_process_exec'
import re
import sys
from collections import Counter

MIN_CRASHES = 3    # crashes of one program name in the slice
MAX_BASE = 0       # ... and none before
# Bars set 13-12-2026 from the mechanism, before any tool run on labelled runs (T0.5; probe.py on fault run 1 showed
# 9 SIGSEGVs crashloop_c -> itself with code 1 in 20 s, none before).
# Rule history:
#   13-12-2026, calibration on the 419 new runs: signal_kill__controlled-java__default__fault__r1, r2, r3 fired: the
#   JVM raises SIGSEGV for itself on purpose at every start (safepoint polls, implicit null checks) and handles it;
#   there the JVM was being killed by SIGKILL from another process (blueprint 91). A program that other processes
#   kill at least half as often as it "crashes" is not counted (MAX_KILLED_SHARE).
MAX_KILLED_SHARE = 0.5
FATAL = {"1", "2", "3", "9", "15"}
CRASH = {"4": "SIGILL", "6": "SIGABRT", "7": "SIGBUS", "8": "SIGFPE", "11": "SIGSEGV"}
LINE = re.compile(r'^\[[\d:.]+\] \([^)]*\) \S+ signal_generate: \{ cpu_id = \d+ \}, \{ pid = (\d+), tid = (\d+), '
                  r'procname = "([^"]*)".*?\{ sig = (\d+), errno = -?\d+, code = (-?\d+), comm = "([^"]*)", pid = (\d+)')
EXEC = re.compile(r'^\[[\d:.]+\] \([^)]*\) \S+ sched_process_exec: \{ cpu_id = \d+ \}, \{ pid = \d+, tid = \d+, procname = "([^"]*)"')


def read(lines):
    crashes, kinds, execs, killed = Counter(), Counter(), Counter(), Counter()
    for line in lines:
        m = LINE.match(line)
        if m:
            spid, stid, sname, sig, code, tname, tpid = m.groups()
            if sig in CRASH and (tpid in (spid, stid) or int(code) > 0):
                crashes[tname] += 1; kinds[(tname, CRASH[sig])] += 1
            elif sig in FATAL and code in ("0", "-6") and spid != tpid and sname != tname:
                killed[tname] += 1
            continue
        e = EXEC.match(line)
        if e:
            execs[e.group(1)] += 1
    for t in list(crashes):
        if killed[t] >= MAX_KILLED_SHARE * crashes[t]:
            del crashes[t]
    return crashes, kinds, execs


def report(b, f, secs):
    bc, _, _ = b
    fc, fk, fe = f
    rows = sorted(((n, t, bc[t]) for t, n in fc.items()), reverse=True)
    print(f"{'program':16} {'crashes':>8} {'before':>7}  signals")
    for n, t, bn in rows[:8]:
        print(f"{t[:16]:16} {n:>8} {bn:>7}  " + ", ".join(f"{k[1]} {v}" for k, v in fk.items() if k[0] == t))
    hit = [r for r in rows if r[0] >= MIN_CRASHES and r[2] <= MAX_BASE]
    if hit:
        n, t, bn = hit[0]
        sigs = ", ".join(f"{k[1]} {v}" for k, v in fk.items() if k[0] == t)
        print(f"VERDICT: A PROGRAM CRASHES ON ITS OWN FAULT: {t} crashed {n} times in {secs:g} s ({sigs}; {bn} before); "
              f"{t} was started {fe[t]} times in the slice")
    elif rows:
        n, t, bn = rows[0]
        print(f"VERDICT: NO CRASH LOOP (most: {t} {n} crashes, {bn} before; the bars are {MIN_CRASHES} in the slice and none before)")
    else:
        print("VERDICT: NO CRASH LOOP (no fatal fault signal in the slice)")


def selftest():
    def sg(i, sig=11, code=1, spid=30, tpid=30):
        sender = "w" if spid == tpid else "bash"
        return (f'[00:00:{i:09.6f}] (+0.0) h signal_generate: {{ cpu_id = 0 }}, {{ pid = {spid}, tid = {spid}, procname = "{sender}" }}, '
                f'{{ sig = {sig}, errno = 0, code = {code}, comm = "w", pid = {tpid}, group = 1, result = 0 }}')
    crash = [sg(i) for i in range(5)]
    kill = [sg(i, 9, 0, 20, 30) for i in range(5)]
    jvm = [sg(i, 11, 1, 30, 30) for i in range(5)] + [sg(i, 9, 0, 20, 30) for i in range(5)]
    import io, contextlib
    for f, want in ((crash, "A PROGRAM CRASHES ON ITS OWN FAULT"), ([], "NO CRASH LOOP"), (kill, "NO CRASH LOOP"),
                    (jvm, "NO CRASH LOOP")):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            report(read([]), read(f), 20)
        assert want in buf.getvalue(), buf.getvalue()
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit()
    if len(sys.argv) != 4:
        sys.exit("usage: crash_sig.py <baseline_slice> <fault_slice> <secs>")
    report(read(open(sys.argv[1], errors="replace")), read(open(sys.argv[2], errors="replace")), float(sys.argv[3]))
