#!/usr/bin/env python3
"""call_times.py - T0.5 analysis helper (not a blueprint tool): per system call of the processes whose name starts
with a prefix, the number of calls, their mean and their p99 time, in the baseline and the suspect slice of one run.
Shows WHICH call carries the wait before a tool's bars are set.

    python3 call_times.py <base.txt> <fault.txt> <procname prefix> [top]
"""
import re
import sys
from collections import defaultdict

LINE = re.compile(r'^\[(\d\d):(\d\d):([\d.]+)\] \([^)]*\) \S+ syscall_(entry|exit)_(\w+): \{ cpu_id = \d+ \}, '
                  r'\{ pid = \d+, tid = (\d+), procname = "([^"]*)"')


def read(path, prefix):
    pend, dur = {}, defaultdict(list)
    for line in open(path, errors="replace"):
        m = LINE.match(line)
        if not m or not m.group(7).startswith(prefix):
            continue
        t = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
        kind, sc, tid = m.group(4), m.group(5), m.group(6)
        if kind == "entry":
            pend[tid] = (sc, t)
        elif tid in pend and pend[tid][0] == sc:
            dur[sc].append((t - pend.pop(tid)[1]) * 1e3)
    return dur


def stats(v):
    if not v:
        return 0, 0.0, 0.0
    s = sorted(v)
    return len(s), sum(s) / len(s), s[min(len(s) - 1, int(len(s) * 0.99))]


b, f = read(sys.argv[1], sys.argv[3]), read(sys.argv[2], sys.argv[3])
top = int(sys.argv[4]) if len(sys.argv) > 4 else 15
keys = sorted(set(b) | set(f), key=lambda k: -sum(f.get(k, [])))[:top]
print(f"{'call':20} {'n before':>9} {'mean ms':>8} {'p99 ms':>8} | {'n during':>9} {'mean ms':>8} {'p99 ms':>8} {'total s during':>14}")
for k in keys:
    nb, mb, pb = stats(b.get(k, [])); nf, mf, pf = stats(f.get(k, []))
    print(f"{k:20} {nb:>9} {mb:>8.3f} {pb:>8.3f} | {nf:>9} {mf:>8.3f} {pf:>8.3f} {sum(f.get(k, [])) / 1e3:>14.2f}")
