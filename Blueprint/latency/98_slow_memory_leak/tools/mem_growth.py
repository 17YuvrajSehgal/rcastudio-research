#!/usr/bin/env python3
# mem_growth.py - find a long-running process that keeps taking memory from the kernel and never gives it back
# (a slow memory leak).
#
# A program gets memory from the kernel with mmap (anonymous) and brk, and returns it with munmap (and a brk that
# shrinks). A healthy steady program takes and returns about as much as it uses; its net growth over a minute is
# near zero once warm. A leak takes a little more every second and returns none of it: the net growth stays
# positive, slice after slice, while nothing in the program's work changes. Seen from the kernel: successful mmaps
# minus munmaps, plus brk growth, per process.
#
# Per process seen in the baseline (a process that started in the slice is not counted: start-up is growth):
#   net growth   bytes mapped (successful anonymous and file mmap lengths) - bytes unmapped + brk growth, now and before
#
# Usage:
#   python3 mem_growth.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   python3 mem_growth.py --selftest
#   both slices: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt 'syscall_(entry|exit)_(mmap|munmap|brk)|sched_switch'
import re
import sys
from collections import defaultdict

MIN_GROWTH_MB = 10.0     # net growth of one process in the slice
MIN_RATE_MB_S = 0.25     # ... at least this per second
MAX_BASE_SHARE = 0.2     # net growth before is at most this share of the growth now (a steady leak shows in both
                         # slices only if the baseline is inside the leak; the baseline here is before it)
# Bars set 13-12-2026 from the mechanism, before any tool run on labelled runs (T0.5; fault run 1 showed the
# program's net growth 0 -> 20 MB in 20 s in C, Go and Python, 0 in the healthy twin).
MAX_RATE_MB_S = 5.0      # faster growth is a backlog or a runtime reserving its heap, not a slow leak
MIN_STEADY = 4           # the growth shows in at least this many of the slice's 5 parts (steady, not one burst)
WORK_BAND = (0.8, 1.25)  # the process's scheduling activity (sched_switch count), slice over baseline: unchanged
# Rule history (13-12-2026, calibration on the 419 new runs):
#   - all 9 own runs missed: the slice held only the memory calls, so the program (none before) was not 'seen in
#     the baseline': sched_switch added to the slice (usage line), no bar changed.
#   - poison_message go r1-r3 fired (the consumer's queue grew 142 MB in 20 s, 7 MB/s) and ptrace_attached java r1
#     (the JVM mapped 585 MB at once): fast growth is not a slow leak: MAX_RATE_MB_S. oom_kill java r3 fired on
#     systemd-journal mapping its journal FILE (12 MB): only anonymous memory counts now (fd -1 / MAP_ANONYMOUS),
#     and the growth must be steady across the slice (MIN_STEADY).
#   - 14-12-2026, sweep of all 1498 runs: 18 other runs fired. On 13 of them the growing process's work fell to
#     0.0-0.49 of its baseline (sched_switch count; requests piling up in memory during a slowdown: network faults,
#     a CPU cap, a slow database, a blocked event loop), while on the 9 own runs it stayed at 0.95-1.07. A slow leak
#     grows memory with the work unchanged: WORK_BAND added. Left as look-alikes (work unchanged): a Node consumer
#     whose queue backs up, the Sock Shop front-end in mtu_blackhole r1 and r5, svc_mem_cap subtle r1.
LINE = re.compile(r'syscall_(entry|exit)_(mmap|munmap|brk): \{ cpu_id = \d+ \}, \{ pid = (\d+), tid = (\d+), '
                  r'procname = "([^"]*)".*?\{ (.*) \}\s*$')
ANY = re.compile(r'\{ pid = (\d+), tid = \d+, procname = "([^"]*)"')


T = re.compile(r'^\[(\d\d):(\d\d):([\d.]+)\]')


def read(lines):
    net, names, pend, brk0, brk1 = defaultdict(int), {}, {}, {}, {}
    work = defaultdict(int)
    parts, t0 = defaultdict(lambda: [0] * 5), None
    for line in lines:
        m = LINE.search(line)
        if not m:
            a = ANY.search(line)
            if a:
                names.setdefault(a.group(1), a.group(2))
                if " sched_switch: " in line:
                    work[a.group(1)] += 1
            continue
        kind, sc, pid, tid, name, args = m.groups()
        names.setdefault(pid, name)
        tm = T.match(line)
        t = int(tm.group(1)) * 3600 + int(tm.group(2)) * 60 + float(tm.group(3)) if tm else 0.0
        t0 = t if t0 is None else t0
        k = min(4, max(0, int((t - t0) / 4)))          # which fifth of a 20 s slice
        a = dict(x.split(" = ", 1) for x in args.split(", ") if " = " in x)
        try:
            if sc == "mmap" and kind == "entry":
                anon = a.get("fd", "-1") == "-1" or int(a.get("flags", "0"), 0) & 0x20
                pend[tid] = int(a.get("len", "0"), 0) if anon else 0
            elif sc == "mmap" and kind == "exit" and tid in pend:
                ln = pend.pop(tid)
                if not a.get("ret", "-1").startswith("-"):
                    net[pid] += ln; parts[pid][k] += ln
            elif sc == "munmap" and kind == "entry":
                ln = int(a.get("len", "0"), 0)
                net[pid] -= ln; parts[pid][k] -= ln
            elif sc == "brk" and kind == "exit":
                v = int(a.get("ret", "0"), 0)
                if pid in brk1 and abs(v - brk1[pid]) < 2**34:
                    parts[pid][k] += v - brk1[pid]
                brk0.setdefault(pid, v); brk1[pid] = v
        except ValueError:
            continue
    for p in brk1:
        d = brk1[p] - brk0[p]
        if abs(d) < 2**34:          # a new program image (exec) moves the break: not growth
            net[p] += d
    steady = {p: sum(1 for x in v if x > 0) for p, v in parts.items()}
    return net, names, steady, work


def report(b, f, secs):
    bnet, bnames, _, bwork = b
    fnet, fnames, fsteady, fwork = f
    mb = 2**20
    rows = sorted(((v / mb, p, fnames.get(p, "?"), bnet.get(p, 0) / mb, fsteady.get(p, 0), fwork[p] / max(bwork[p], 1))
                   for p, v in fnet.items() if p in bnames), reverse=True)
    print(f"{'pid':>8} {'process':16} {'net growth MB':>13} {'before MB':>9} {'parts growing':>13} {'work now/before':>15}")
    for g, p, name, bg, st, wr in rows[:8]:
        print(f"{p:>8} {name[:16]:16} {g:>13.1f} {bg:>9.1f} {st:>11}/5 {wr:>15.2f}")
    hit = [r for r in rows if r[0] >= MIN_GROWTH_MB and MIN_RATE_MB_S <= r[0] / secs <= MAX_RATE_MB_S
           and r[3] <= MAX_BASE_SHARE * r[0] and r[4] >= MIN_STEADY and WORK_BAND[0] <= r[5] <= WORK_BAND[1]]
    if hit:
        g, p, name, bg, st, wr = hit[0]
        print(f"VERDICT: A PROCESS KEEPS TAKING MEMORY AND NEVER RETURNS IT: {name} (pid {p}) grew by {g:.1f} MB in {secs:g} s "
              f"({g / secs:.2f} MB a second, in {st} of 5 parts) of anonymous memory it did not give back ({bg:.1f} MB before), while its work stayed the same (x{wr:.2f})")
    elif rows:
        g, p, name, bg, st, wr = rows[0]
        print(f"VERDICT: NO STEADY MEMORY GROWTH (most: {name} (pid {p}) {g:.1f} MB in {st} of 5 parts, {bg:.1f} MB before; the "
              f"bars are {MIN_GROWTH_MB:g} MB, {MIN_RATE_MB_S:g}-{MAX_RATE_MB_S:g} MB/s, {MIN_STEADY} of 5 parts, work x{wr:.2f} "
              f"within {WORK_BAND[0]}-{WORK_BAND[1]}, at most "
              f"{MAX_BASE_SHARE:.0%} of that before)")
    else:
        print("VERDICT: NO STEADY MEMORY GROWTH (no process seen in the baseline mapped memory)")


def selftest():
    def mm(i, pid=10, ln=1 << 20):
        h = f'{{ cpu_id = 0 }}, {{ pid = {pid}, tid = {pid}, procname = "svc" }}'
        return [f'[00:00:{i:09.6f}] (+0.0) h syscall_entry_mmap: {h}, {{ addr = 0x0, len = {ln}, prot = 3, flags = 34, fd = -1, offset = 0 }}',
                f'[00:00:{i:09.6f}] (+0.0) h syscall_exit_mmap: {h}, {{ ret = 0x7F0000000000 }}']
    def un(i, pid=10, ln=1 << 20):
        return f'[00:00:{i:09.6f}] (+0.0) h syscall_entry_munmap: {{ cpu_id = 0 }}, {{ pid = {pid}, tid = {pid}, procname = "svc" }}, {{ addr = 0x7F0000000000, len = {ln} }}'
    def sw(i, pid=10):
        return f'[00:00:{i:09.6f}] (+0.0) h sched_switch: {{ cpu_id = 0 }}, {{ pid = {pid}, tid = {pid}, procname = "svc" }}, {{ x = 1 }}'
    work = [sw(i + 0.25) for i in range(20)]
    steady = [x for i in range(20) for x in mm(i) + [un(i + 0.5)]] + work
    leak = [x for i in range(20) for x in mm(i)] + work
    import io, contextlib
    for f, want in ((leak, "KEEPS TAKING MEMORY"), (steady, "NO STEADY MEMORY GROWTH")):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            report(read(steady), read(f), 20)
        assert want in buf.getvalue(), buf.getvalue()
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit()
    if len(sys.argv) != 4:
        sys.exit("usage: mem_growth.py <baseline_slice> <fault_slice> <secs>")
    report(read(open(sys.argv[1], errors="replace")), read(open(sys.argv[2], errors="replace")), float(sys.argv[3]))
