#!/usr/bin/env python3
"""firstlook.py - Step 2 of METHOD.md (contrast) for one run: what changes in the kernel trace between 20 s before
the fault and 20 s inside it. Reads babeltrace2 text on stdin twice (baseline, then fault), split by a marker line.

    { bt BASE; echo '=== FAULT'; bt FAULT; } | python3 firstlook.py <target comm prefix> [top]

Prints, for the whole host and for the target's processes (procname starts with the prefix):
  - event counts per name, before and during, sorted by the largest change
  - failed system calls (syscall_exit_* with ret < 0) per call and error code, before and during
No bars and no verdict: this only shows where the signal is, so a tool's bars can be set from the mechanism.
"""
import re
import sys
from collections import Counter

EV = re.compile(r'^\[[^\]]+\] \([^)]*\) \S+ (\w+): \{ cpu_id = \d+ \}, \{ pid = (\d+), tid = \d+, procname = "([^"]*)"')
RET = re.compile(r'ret = (-\d+)')
prefix = sys.argv[1]
top = int(sys.argv[2]) if len(sys.argv) > 2 else 25
side = 0
host, tgt, err = [Counter(), Counter()], [Counter(), Counter()], [Counter(), Counter()]
procs = [Counter(), Counter()]
for line in sys.stdin:
    if line.startswith("=== FAULT"):
        side = 1
        continue
    m = EV.match(line)
    if not m:
        continue
    ev, name = m.group(1), m.group(3)
    host[side][ev] += 1
    if name.startswith(prefix):
        tgt[side][ev] += 1
        procs[side][name] += 1
        if ev.startswith("syscall_exit_"):
            r = RET.search(line)
            if r:
                err[side][f"{ev[13:]} {r.group(1)}"] += 1


def table(title, c, n=top):
    keys = sorted(set(c[0]) | set(c[1]), key=lambda k: -abs(c[1][k] - c[0][k]))[:n]
    print(f"\n## {title}  (before -> during, 20 s each)")
    for k in keys:
        b, f = c[0][k], c[1][k]
        ratio = f"x{f / b:.1f}" if b else "new"
        print(f"  {k:48s} {b:>9} -> {f:>9}  {ratio}")


table("host events", host)
table(f"target ({prefix}*) events", tgt)
table(f"target ({prefix}*) failed system calls", err, 15)
print(f"\ntarget threads by name: before {dict(procs[0].most_common(5))}; during {dict(procs[1].most_common(5))}")
