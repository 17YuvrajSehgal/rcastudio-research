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
#   both slices: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt 'syscall_(entry|exit)_(mmap|munmap|brk)'
import re
import sys
from collections import defaultdict

MIN_GROWTH_MB = 10.0     # net growth of one process in the slice
MIN_RATE_MB_S = 0.25     # ... at least this per second
MAX_BASE_SHARE = 0.2     # net growth before is at most this share of the growth now (a steady leak shows in both
                         # slices only if the baseline is inside the leak; the baseline here is before it)
# Bars set 13-12-2026 from the mechanism, before any tool run on labelled runs (T0.5; fault run 1 showed the
# program's net growth 0 -> 20 MB in 20 s in C, Go and Python, 0 in the healthy twin).
LINE = re.compile(r'syscall_(entry|exit)_(mmap|munmap|brk): \{ cpu_id = \d+ \}, \{ pid = (\d+), tid = (\d+), '
                  r'procname = "([^"]*)".*?\{ (.*) \}\s*$')
ANY = re.compile(r'\{ pid = (\d+), tid = \d+, procname = "([^"]*)"')


def read(lines):
    net, names, pend, brk0, brk1 = defaultdict(int), {}, {}, {}, {}
    for line in lines:
        m = LINE.search(line)
        if not m:
            a = ANY.search(line)
            if a:
                names.setdefault(a.group(1), a.group(2))
            continue
        kind, sc, pid, tid, name, args = m.groups()
        names.setdefault(pid, name)
        a = dict(x.split(" = ", 1) for x in args.split(", ") if " = " in x)
        try:
            if sc == "mmap" and kind == "entry":
                pend[tid] = int(a.get("len", "0"), 0)
            elif sc == "mmap" and kind == "exit" and tid in pend:
                ln = pend.pop(tid)
                if not a.get("ret", "-1").startswith("-"):
                    net[pid] += ln
            elif sc == "munmap" and kind == "entry":
                net[pid] -= int(a.get("len", "0"), 0)
            elif sc == "brk" and kind == "exit":
                v = int(a.get("ret", "0"), 0)
                brk0.setdefault(pid, v); brk1[pid] = v
        except ValueError:
            continue
    for p in brk1:
        d = brk1[p] - brk0[p]
        if abs(d) < 2**34:          # a new program image (exec) moves the break: not growth
            net[p] += d
    return net, names


def report(b, f, secs):
    bnet, bnames = b
    fnet, fnames = f
    mb = 2**20
    rows = sorted(((v / mb, p, fnames.get(p, "?"), bnet.get(p, 0) / mb) for p, v in fnet.items() if p in bnames), reverse=True)
    print(f"{'pid':>8} {'process':16} {'net growth MB':>13} {'before MB':>9}")
    for g, p, name, bg in rows[:8]:
        print(f"{p:>8} {name[:16]:16} {g:>13.1f} {bg:>9.1f}")
    hit = [r for r in rows if r[0] >= MIN_GROWTH_MB and r[0] / secs >= MIN_RATE_MB_S and r[3] <= MAX_BASE_SHARE * r[0]]
    if hit:
        g, p, name, bg = hit[0]
        print(f"VERDICT: A PROCESS KEEPS TAKING MEMORY AND NEVER RETURNS IT: {name} (pid {p}) grew by {g:.1f} MB in {secs:g} s "
              f"({g / secs:.2f} MB a second) of mappings it did not give back ({bg:.1f} MB before)")
    elif rows:
        g, p, name, bg = rows[0]
        print(f"VERDICT: NO STEADY MEMORY GROWTH (most: {name} (pid {p}) {g:.1f} MB, {bg:.1f} MB before; the bars are "
              f"{MIN_GROWTH_MB:g} MB and {MIN_RATE_MB_S:g} MB/s, at most {MAX_BASE_SHARE:.0%} of that before)")
    else:
        print("VERDICT: NO STEADY MEMORY GROWTH (no process seen in the baseline mapped memory)")


def selftest():
    def mm(i, pid=10, ln=1 << 20):
        h = f'{{ cpu_id = 0 }}, {{ pid = {pid}, tid = {pid}, procname = "svc" }}'
        return [f'[00:00:{i:09.6f}] (+0.0) h syscall_entry_mmap: {h}, {{ addr = 0x0, len = {ln}, prot = 3, flags = 34, fd = -1, offset = 0 }}',
                f'[00:00:{i:09.6f}] (+0.0) h syscall_exit_mmap: {h}, {{ ret = 0x7F0000000000 }}']
    def un(i, pid=10, ln=1 << 20):
        return f'[00:00:{i:09.6f}] (+0.0) h syscall_entry_munmap: {{ cpu_id = 0 }}, {{ pid = {pid}, tid = {pid}, procname = "svc" }}, {{ addr = 0x7F0000000000, len = {ln} }}'
    steady = [x for i in range(20) for x in mm(i) + [un(i + 0.5)]]
    leak = [x for i in range(20) for x in mm(i)]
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
