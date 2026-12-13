#!/usr/bin/env python3
# netrx_flood.py - find a flood of received packets whose kernel work (NET_RX softirq) takes CPU time from the
# programs on one CPU.
#
# Every received packet is processed in the NET_RX softirq (vector 3), on the CPU that took it, before any program
# there runs again. A flood of small packets (a misbehaving client, a broadcast storm, an attack) makes NET_RX run
# many more times: the time adds up on that CPU and the program pinned or scheduled there gets less CPU. Each run is
# as cheap as before; there are just many more. A costlier receive path for the SAME traffic (blueprint 89) is the
# opposite.
#
# Per CPU, in both slices:
#   NET_RX runs   irq_softirq_entry/exit pairs with vec 3: count and total time
#
# Usage:
#   python3 netrx_flood.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   python3 netrx_flood.py --selftest
#   both slices: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt 'irq_softirq_(entry|exit)'
import re
import sys
from collections import Counter, defaultdict

MIN_RUN_RISE = 5.0   # NET_RX runs on the busiest CPU, slice over baseline (host-wide count used for the baseline)
MIN_TOTAL_S = 1.0    # NET_RX time on that CPU in the slice (5% of it over 20 s)
# Bars set 13-12-2026 from the mechanism, before any tool run on labelled runs (T0.5; probe.py on fault run 1 showed
# NET_RX runs 18,487 -> 536,969 host-wide, mean 8.8 -> 4.7 us per run, total 0.16 -> 2.5 s).
LINE = re.compile(r'^\[(\d\d):(\d\d):([\d.]+)\] \([^)]*\) \S+ irq_softirq_(entry|exit): \{ cpu_id = (\d+) \}.*?vec = (\d+)')


def read(lines):
    pend, n, tot = {}, Counter(), defaultdict(float)
    for line in lines:
        m = LINE.match(line)
        if not m or m.group(6) != "3":
            continue
        t = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
        cpu = m.group(5)
        if m.group(4) == "entry":
            pend[cpu] = t
        elif cpu in pend:
            d = t - pend.pop(cpu)
            if 0 <= d < 1:
                n[cpu] += 1; tot[cpu] += d
    return n, tot


def report(b, f, secs):
    (bn, bt), (fn, ft) = b, f
    rows = sorted(((ft[c], c, fn[c], bn[c], bt[c]) for c in fn), reverse=True)
    print(f"{'cpu':>4} {'NET_RX runs':>11} {'time s':>7} {'before runs':>11} {'time s':>7}")
    for tt, c, n, b_n, b_t in rows[:6]:
        print(f"{c:>4} {n:>11} {tt:>7.3f} {b_n:>11} {b_t:>7.3f}")
    tb, tf = sum(bn.values()), sum(fn.values())
    if rows:
        tt, c, n, b_n, b_t = rows[0]
        rise = n / max(b_n, max(tb / max(len(bn), 1), 1))   # this CPU's runs over its own (or the mean CPU's) baseline
        if rise >= MIN_RUN_RISE and tt >= MIN_TOTAL_S:
            print(f"VERDICT: A PACKET FLOOD KEEPS ONE CPU IN NETWORK RECEIVE WORK: CPU {c} ran NET_RX {n} times in {secs:g} s "
                  f"({b_n} before, x{rise:.0f}), {tt:.2f} s of its time, {tt / n * 1e6:.1f} us per run; host-wide {tf} runs "
                  f"({tb} before)")
            return
        print(f"VERDICT: NO PACKET FLOOD (busiest CPU {c}: {n} NET_RX runs, {b_n} before, x{rise:.1f}, {tt:.2f} s; the bars are "
              f"x{MIN_RUN_RISE:g} runs and {MIN_TOTAL_S:g} s on one CPU)")
    else:
        print("VERDICT: NO PACKET FLOOD (no NET_RX work in the slice)")


def selftest():
    def runs(k, d, cpu=1, step=0.001):
        return [x for i in range(k) for x in (
            f'[00:00:{i * step:09.6f}] (+0.0) h irq_softirq_entry: {{ cpu_id = {cpu} }}, {{ pid = 0, tid = 0, procname = "s" }}, {{ vec = 3, name = 1 }}',
            f'[00:00:{i * step + d:09.6f}] (+0.0) h irq_softirq_exit: {{ cpu_id = {cpu} }}, {{ pid = 0, tid = 0, procname = "s" }}, {{ vec = 3, name = 1 }}')]
    base, flood, costly = runs(9000, 0.00001), runs(200000, 0.000005, step=0.0001), runs(9000, 0.0003)
    import io, contextlib
    for f, want in ((flood, "A PACKET FLOOD"), (base, "NO PACKET FLOOD"), (costly, "NO PACKET FLOOD")):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            report(read(base), read(f), 20)
        assert want in buf.getvalue(), buf.getvalue()
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit()
    if len(sys.argv) != 4:
        sys.exit("usage: netrx_flood.py <baseline_slice> <fault_slice> <secs>")
    report(read(open(sys.argv[1], errors="replace")), read(open(sys.argv[2], errors="replace")), float(sys.argv[3]))
