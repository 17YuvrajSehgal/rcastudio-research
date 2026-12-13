#!/usr/bin/env python3
# busy_orphans.py - find busy processes left running after the job that started them has ended (orphans).
#
# A job that starts helper processes and exits without stopping them leaves them behind: the kernel gives them a new
# parent (init or a subreaper) and they keep running. If they are busy (a loop, a poller), every job that ends this
# way adds more of them, and the host's CPU fills up with work nobody waits for.
#
# In the suspect slice:
#   orphans   processes forked in the slice whose parent exited in the slice while they stayed alive, and their CPU
#             time (sched_stat_runtime) after the parent's exit
#   busy CPU  CPU time of all processes with the orphans' name, now and before
#
# Usage:
#   python3 busy_orphans.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   python3 busy_orphans.py --selftest
#   both slices: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt 'sched_process_(fork|exit)|sched_stat_runtime'
import re
import sys
from collections import Counter, defaultdict

MIN_ORPHANS = 2       # busy orphans in the slice
MIN_ORPHAN_CPU_S = 1.0  # CPU time of each counted orphan after its parent exited
MIN_CPU_RISE = 2.0    # CPU of all processes with the orphans' name, slice over baseline
# Bars set 13-12-2026 from the mechanism, before any tool run on labelled runs (T0.5; fault run 1 showed busy bash
# processes using 182 CPU-seconds in 20 s, 20 before, 2 more every 10 s).
HEAD = re.compile(r'^\[(\d\d):(\d\d):([\d.]+)\] \([^)]*\) \S+ (sched_process_fork|sched_process_exit|sched_stat_runtime): '
                  r'\{ cpu_id = \d+ \}, \{ pid = (\d+), tid = (\d+), procname = "([^"]*)"')
FORK = re.compile(r'parent_pid = (\d+).*?child_comm = "([^"]*)", child_tid = (\d+)')
RUNTIME = re.compile(r'runtime = (\d+)')


def read(lines):
    parent, cname, exit_t, cpu_after, cpu_name = {}, {}, {}, defaultdict(int), Counter()
    for line in lines:
        m = HEAD.match(line)
        if not m:
            continue
        t = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
        ev, pid, tid, name = m.group(4), m.group(5), m.group(6), m.group(7)
        if ev == "sched_process_fork":
            f = FORK.search(line)
            if f:
                parent[f.group(3)] = f.group(1); cname[f.group(3)] = f.group(2)
        elif ev == "sched_process_exit":
            if pid == tid:
                exit_t[pid] = t
        else:
            r = RUNTIME.search(line)
            if r:
                cpu_name[name] += int(r.group(1))
                p = parent.get(tid)
                if p in exit_t and tid not in exit_t:
                    cpu_after[tid] += int(r.group(1))
    orphans = {c: cpu_after[c] / 1e9 for c in cpu_after if c not in exit_t and cpu_after[c] / 1e9 >= MIN_ORPHAN_CPU_S}
    return orphans, cname, cpu_name


def report(b, f, secs):
    bo, _, bcpu = b
    fo, fname, fcpu = f
    names = Counter(fname[c] for c in fo)
    print(f"{'pid':>8} {'name':16} {'CPU s after its parent exited':>30}")
    for c, s in sorted(fo.items(), key=lambda kv: -kv[1])[:8]:
        print(f"{c:>8} {fname[c][:16]:16} {s:>30.2f}")
    if names:
        name, k = names.most_common(1)[0]
        now, before = fcpu[name] / 1e9, bcpu[name] / 1e9
        rise = now / max(before, 0.01)
        print(f"processes named {name}: {now:.1f} CPU s now, {before:.1f} before")
        if k >= MIN_ORPHANS and rise >= MIN_CPU_RISE:
            print(f"VERDICT: BUSY PROCESSES ARE LEFT BEHIND (ORPHANS): {k} {name} processes kept running after the job that started "
                  f"them exited, {sum(s for c, s in fo.items() if fname[c] == name):.1f} CPU s in {secs:g} s; all {name} processes "
                  f"use {now:.1f} CPU s ({before:.1f} before, x{rise:.1f})")
            return
        print(f"VERDICT: NO BUSY ORPHANS ({k} busy {name} orphans, CPU x{rise:.1f}; the bars are {MIN_ORPHANS} orphans with "
              f"{MIN_ORPHAN_CPU_S:g}+ CPU s each and x{MIN_CPU_RISE:g} CPU for that name)")
    else:
        print("VERDICT: NO BUSY ORPHANS (no process kept running on the CPU after its parent exited)")


def selftest():
    def fork(t, par, child):
        return (f'[00:00:{t:09.6f}] (+0.0) h sched_process_fork: {{ cpu_id = 0 }}, {{ pid = {par}, tid = {par}, procname = "job" }}, '
                f'{{ parent_comm = "job", parent_tid = {par}, parent_pid = {par}, parent_ns_inum = 1, child_comm = "spin", child_tid = {child} }}')
    def ex(t, pid):
        return f'[00:00:{t:09.6f}] (+0.0) h sched_process_exit: {{ cpu_id = 0 }}, {{ pid = {pid}, tid = {pid}, procname = "job" }}, {{ x = 0 }}'
    def run(t, pid, ns=100_000_000):
        return (f'[00:00:{t:09.6f}] (+0.0) h sched_stat_runtime: {{ cpu_id = 0 }}, {{ pid = {pid}, tid = {pid}, procname = "spin" }}, '
                f'{{ comm = "spin", tid = {pid}, runtime = {ns}, vruntime = 1 }}')
    fault = [fork(1, 50, 60), fork(1.1, 50, 61), ex(2, 50)] + [run(3 + i * 0.1, c) for i in range(40) for c in (60, 61)]
    import io, contextlib
    for f, want in ((fault, "BUSY PROCESSES ARE LEFT BEHIND"), ([], "NO BUSY ORPHANS")):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            report(read([]), read(f), 20)
        assert want in buf.getvalue(), buf.getvalue()
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit()
    if len(sys.argv) != 4:
        sys.exit("usage: busy_orphans.py <baseline_slice> <fault_slice> <secs>")
    report(read(open(sys.argv[1], errors="replace")), read(open(sys.argv[2], errors="replace")), float(sys.argv[3]))
