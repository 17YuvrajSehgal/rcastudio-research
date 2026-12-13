#!/usr/bin/env python3
# timer_late.py - find a process whose timers fire much later than it asked for (a large timer slack).
#
# Each thread has a timer slack (prctl PR_SET_TIMERSLACK, default 50 us): the kernel may fire its sleep and timer
# wake-ups up to that much late, to group wake-ups and save power. With a large slack (tens of ms, set by the
# program, a library, or a cgroup/systemd setting) a periodic task wakes late every time, while its CPU is idle:
# no run-queue wait, no lock, the timer itself expires late. hrtimer_start records the soft expiry the task asked
# for (softexpires) and the hard limit (expires = softexpires + slack); hrtimer_expire_entry records when it fired.
#
# Per process seen in the baseline:
#   timers     hrtimers it started that expired in the slice, and their lateness (fired - softexpires), p90
#
# Usage:
#   python3 timer_late.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   python3 timer_late.py --selftest
#   both slices: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt 'timer_hrtimer_(start|expire_entry)|sched_switch'
#   (sched_switch names every process that ran, so a process that existed before but made none of the counted
#   calls still counts as seen in the baseline; added 13-12-2026 after tools 82, 98 and 99 missed their own program)
import re
import sys
from collections import defaultdict

MIN_TIMERS = 100     # timers of one process that fired in the slice
MIN_P90_MS = 10.0    # their p90 lateness in the slice
MAX_BASE_P90_MS = 2.0  # ... and at most this before (a process that was always late is not a change)
# Bars set 13-12-2026 from the mechanism, before any tool run on labelled runs (T0.5; probe.py on fault run 1
# showed the program's timer lateness p90 0.08 -> 50 ms in C and Python).
START = re.compile(r'^\[[\d:.]+\] \([^)]*\) \S+ timer_hrtimer_start: \{ cpu_id = \d+ \}, \{ pid = (\d+), tid = \d+, '
                   r'procname = "([^"]*)".*?hrtimer = (\w+).*?softexpires = (\d+)')
EXP = re.compile(r'^\[[\d:.]+\] \([^)]*\) \S+ timer_hrtimer_expire_entry: .*?\{ hrtimer = (\w+), now = (\d+)')


def read(lines):
    soft, late, names = {}, defaultdict(list), {}
    for line in lines:
        m = START.match(line)
        if m:
            pid, name, h, s = m.groups()
            soft[h] = (pid, int(s)); names[pid] = name
            continue
        e = EXP.match(line)
        if e and e.group(1) in soft:
            pid, s = soft.pop(e.group(1))
            late[pid].append((int(e.group(2)) - s) / 1e6)
    return late, names


def p90(v):
    s = sorted(v)
    return s[int(len(s) * 0.9)] if s else 0.0


def report(b, f, secs):
    bl, bnames = b
    fl, fnames = f
    rows = sorted(((p90(v), p, fnames.get(p, "?"), len(v), p90(bl.get(p, [])), len(bl.get(p, [])))
                   for p, v in fl.items() if p in bnames), reverse=True)
    print(f"{'pid':>8} {'process':16} {'timers':>7} {'p90 late ms':>11} {'before':>7} {'p90 late ms':>11}")
    for l90, p, name, n, b90, bn in rows[:8]:
        print(f"{p:>8} {name[:16]:16} {n:>7} {l90:>11.3f} {bn:>7} {b90:>11.3f}")
    hit = [r for r in rows if r[3] >= MIN_TIMERS and r[0] >= MIN_P90_MS and r[4] <= MAX_BASE_P90_MS]
    if hit:
        l90, p, name, n, b90, bn = hit[0]
        print(f"VERDICT: TIMERS FIRE LATE (LARGE TIMER SLACK): {name} (pid {p}): {n} timers in {secs:g} s, 90% fired up to "
              f"{l90:.1f} ms after the time it asked for ({b90:.2f} ms before)")
    elif rows:
        l90, p, name, n, b90, bn = rows[0]
        print(f"VERDICT: TIMERS ON TIME (latest: {name} (pid {p}) p90 {l90:.2f} ms late, {b90:.2f} ms before; the bars are "
              f"{MIN_TIMERS} timers, p90 {MIN_P90_MS:g} ms, at most {MAX_BASE_P90_MS:g} ms before)")
    else:
        print("VERDICT: TIMERS ON TIME (no timers of a process seen in the baseline)")


def selftest():
    def pair(i, late_ns, pid=10):
        s = 1_000_000_000 + i * 10_000_000
        return [f'[00:00:{i * 0.01:09.6f}] (+0.0) h timer_hrtimer_start: {{ cpu_id = 0 }}, {{ pid = {pid}, tid = {pid}, '
                f'procname = "p" }}, {{ hrtimer = 0xA{i}, function = 0x1, expires = {s + 50_000_000}, softexpires = {s}, mode = 1 }}',
                f'[00:00:{i * 0.01 + 0.01:09.6f}] (+0.0) h timer_hrtimer_expire_entry: {{ cpu_id = 0 }}, {{ pid = 0, tid = 0, '
                f'procname = "swapper/0" }}, {{ hrtimer = 0xA{i}, now = {s + late_ns}, function = 0x1 }}']
    base = [x for i in range(300) for x in pair(i, 50_000)]
    fault = [x for i in range(300) for x in pair(i, 49_000_000)]
    import io, contextlib
    for f, want in ((fault, "TIMERS FIRE LATE"), (base, "TIMERS ON TIME")):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            report(read(base), read(f), 20)
        assert want in buf.getvalue(), buf.getvalue()
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit()
    if len(sys.argv) != 4:
        sys.exit("usage: timer_late.py <baseline_slice> <fault_slice> <secs>")
    report(read(open(sys.argv[1], errors="replace")), read(open(sys.argv[2], errors="replace")), float(sys.argv[3]))
