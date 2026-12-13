#!/usr/bin/env python3
# memcg_throttle.py - find a process throttled by its memory group's soft limit (memory.high): its own threads
# reclaim memory again and again, and nothing is killed.
#
# memory.high is the soft memory limit of a cgroup. When the group's use goes over it, the kernel does not kill:
# it makes the task that allocates reclaim pages of its own group first (try_to_free_mem_cgroup_pages, traced as
# mm_vmscan_memcg_reclaim_begin/end in that task) and may make it sleep. The program slows down; no OOM kill.
# Over the HARD limit (memory.max, blueprint 4) the same reclaim happens, but the OOM killer then ends processes
# (SIGKILL sent by the kernel): this tool stands aside when the slice has such kills.
#
# Per process seen in the baseline:
#   reclaims      mm_vmscan_memcg_reclaim_begin in its own threads, now and before, and their total time
# For the slice:
#   kills         signal_generate of SIGKILL (9) at the same time (a hard limit's OOM kills)
#
# Usage:
#   python3 memcg_throttle.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   python3 memcg_throttle.py --selftest
#   both slices: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt 'mm_vmscan_memcg_reclaim_(begin|end)|signal_generate|sched_switch'
#   (sched_switch names every process that ran, so a process that existed before but made none of the counted
#   calls still counts as seen in the baseline; added 13-12-2026 after tools 82, 98 and 99 missed their own program)
import re
import sys
from collections import Counter, defaultdict

MIN_RECLAIMS = 500   # memcg reclaims in one process's threads in the slice (25 a second)
MAX_BASE = 10        # ... and at most this many before
MAX_KILLS = 5        # SIGKILLs in the slice above which it is a hard limit with OOM kills, not memory.high
# Bars set 13-12-2026 from the mechanism, before any tool run on labelled runs (T0.5; fault run 1 showed 2,050 to
# 18,377 memcg reclaims in the program's threads, 0 before).
LINE = re.compile(r'^\[(\d\d):(\d\d):([\d.]+)\] \([^)]*\) \S+ (mm_vmscan_memcg_reclaim_begin|mm_vmscan_memcg_reclaim_end|'
                  r'signal_generate): \{ cpu_id = \d+ \}, \{ pid = (\d+), tid = (\d+), procname = "([^"]*)"')
SIG = re.compile(r'\{ sig = (\d+)')
ANY = re.compile(r'\{ pid = (\d+), tid = \d+, procname = "([^"]*)"')


def read(lines):
    n, tot, names, pend, kills = Counter(), defaultdict(float), {}, {}, 0
    for line in lines:
        m = LINE.match(line)
        if not m:
            a = ANY.search(line)
            if a:
                names[a.group(1)] = a.group(2)
            continue
        t = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
        ev, pid, tid, name = m.group(4), m.group(5), m.group(6), m.group(7)
        names[pid] = name
        if ev == "signal_generate":
            s = SIG.search(line)
            kills += bool(s and s.group(1) == "9")
        elif ev.endswith("begin"):
            n[pid] += 1; pend[tid] = t
        elif tid in pend:
            tot[pid] += max(0.0, t - pend.pop(tid))
    return n, tot, names, kills


def report(b, f, secs):
    bn, _, bnames, _ = b
    fn, ft, fnames, kills = f
    rows = sorted(((c, p, fnames.get(p, "?"), bn[p], ft[p]) for p, c in fn.items() if p in bnames), reverse=True)
    print(f"{'pid':>8} {'process':16} {'reclaims':>9} {'before':>7} {'time in reclaim s':>17}   SIGKILLs in the slice: {kills}")
    for c, p, name, bc, tt in rows[:8]:
        print(f"{p:>8} {name[:16]:16} {c:>9} {bc:>7} {tt:>17.2f}")
    hit = [r for r in rows if r[0] >= MIN_RECLAIMS and r[3] <= MAX_BASE]
    if hit and kills <= MAX_KILLS:
        c, p, name, bc, tt = hit[0]
        print(f"VERDICT: THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT: {name} (pid {p}) reclaimed its group's memory {c} times "
              f"in {secs:g} s, {tt:.1f} s in reclaim ({bc} before), and nothing was killed ({kills} SIGKILLs)")
    elif hit:
        c, p, name, bc, tt = hit[0]
        print(f"VERDICT: NOT A SOFT-LIMIT THROTTLE: {name} (pid {p}) reclaimed {c} times, but {kills} processes were killed "
              f"(SIGKILL): a hard memory limit with OOM kills (blueprint 4)")
    elif rows:
        c, p, name, bc, tt = rows[0]
        print(f"VERDICT: NOT A SOFT-LIMIT THROTTLE (most: {name} (pid {p}) {c} reclaims, {bc} before; the bars are "
              f"{MIN_RECLAIMS} in the slice and at most {MAX_BASE} before)")
    else:
        print("VERDICT: NOT A SOFT-LIMIT THROTTLE (no memory-group reclaim in a process seen in the baseline)")


def selftest():
    def ev(t, e, pid=10):
        return f'[00:00:{t:09.6f}] (+0.0) h {e}: {{ cpu_id = 0 }}, {{ pid = {pid}, tid = {pid}, procname = "svc" }}, {{ x = 0 }}'
    base = [ev(0.5, "sched_switch")]
    fault = base + [x for i in range(800) for x in (ev(i * 0.02, "mm_vmscan_memcg_reclaim_begin"),
                                                    ev(i * 0.02 + 0.001, "mm_vmscan_memcg_reclaim_end"))]
    kill = [f'[00:00:{i:09.6f}] (+0.0) h signal_generate: {{ cpu_id = 0 }}, {{ pid = 99, tid = 99, procname = "w" }}, '
            f'{{ sig = 9, errno = 0 }}' for i in range(10)]
    import io, contextlib
    for f, want in ((fault, "THROTTLED BY ITS MEMORY GROUP"), (base, "NOT A SOFT-LIMIT"), (fault + kill, "hard memory limit")):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            report(read(base), read(f), 20)
        assert want in buf.getvalue(), buf.getvalue()
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit()
    if len(sys.argv) != 4:
        sys.exit("usage: memcg_throttle.py <baseline_slice> <fault_slice> <secs>")
    report(read(open(sys.argv[1], errors="replace")), read(open(sys.argv[2], errors="replace")), float(sys.argv[3]))
