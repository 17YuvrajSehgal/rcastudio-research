#!/usr/bin/env python3
# netrx_cost.py - find network receive work that became many times more expensive per run, with the same traffic:
# a kernel hot path such as a long firewall rule list checked for every packet.
#
# Received packets are processed in the NET_RX softirq (vector 3): the stack, connection tracking and netfilter
# rules run there for every packet. When the kernel has much more work per packet (thousands of rules checked one by
# one, a costly hook), each NET_RX run takes many times longer while the number of runs (the traffic) stays about
# the same. A packet FLOOD (blueprint 90) is the opposite: many more runs, each as cheap as before.
#
# For the host, in both slices:
#   NET_RX runs   irq_softirq_entry/exit pairs with vec 3 on the same CPU: count, total time, mean time per run
#
# Usage:
#   python3 netrx_cost.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   python3 netrx_cost.py --selftest
#   both slices: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt 'irq_softirq_(entry|exit)'
import re
import sys

MIN_MEAN_RISE = 5.0   # mean NET_RX run time, slice over baseline
MIN_MEAN_US = 50.0    # ... and at least this in the slice
MIN_TOTAL_S = 0.5     # total NET_RX time in the slice (2.5% of one CPU over 20 s)
MAX_RUN_RISE = 2.0    # runs at most this many times the baseline: more runs is a flood, not a costlier path
# Bars set 13-12-2026 from the mechanism, before any tool run on labelled runs (T0.5; probe.py on fault run 1 showed
# NET_RX mean 15 -> 242 us per run, 18,537 -> 18,562 runs, total 0.28 -> 4.5 s).
LINE = re.compile(r'^\[(\d\d):(\d\d):([\d.]+)\] \([^)]*\) \S+ irq_softirq_(entry|exit): \{ cpu_id = (\d+) \}.*?vec = (\d+)')


def read(lines):
    pend, n, tot = {}, 0, 0.0
    for line in lines:
        m = LINE.match(line)
        if not m or m.group(6) != "3":
            continue
        t = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
        if m.group(4) == "entry":
            pend[m.group(5)] = t
        elif m.group(5) in pend:
            d = t - pend.pop(m.group(5))
            if 0 <= d < 1:
                n += 1; tot += d
    return n, tot


def report(b, f, secs):
    (bn, bt), (fn, ft) = b, f
    bm, fm = (bt / bn * 1e6 if bn else 0.0), (ft / fn * 1e6 if fn else 0.0)
    print(f"{'':10} {'NET_RX runs':>11} {'total s':>8} {'mean us':>8}")
    print(f"{'baseline':10} {bn:>11} {bt:>8.3f} {bm:>8.1f}")
    print(f"{'suspect':10} {fn:>11} {ft:>8.3f} {fm:>8.1f}")
    rise, runs = fm / max(bm, 0.01), fn / max(bn, 1)
    if fn and rise >= MIN_MEAN_RISE and fm >= MIN_MEAN_US and ft >= MIN_TOTAL_S and runs <= MAX_RUN_RISE:
        print(f"VERDICT: EACH RECEIVED PACKET COSTS THE KERNEL MORE: network receive work took {fm:.0f} us per run "
              f"({bm:.0f} us before, x{rise:.1f}) for about the same traffic ({fn} runs, {bn} before), {ft:.2f} s in {secs:g} s")
    else:
        print(f"VERDICT: NO COSTLIER RECEIVE PATH (NET_RX {fm:.0f} us per run, {bm:.0f} us before, x{rise:.1f}; runs x{runs:.1f}; "
              f"the bars are x{MIN_MEAN_RISE:g} and {MIN_MEAN_US:g} us per run, {MIN_TOTAL_S:g} s in all, runs at most "
              f"x{MAX_RUN_RISE:g})")


def selftest():
    def runs(k, d, cpu=1):
        return [x for i in range(k) for x in (
            f'[00:00:{i * 0.001:09.6f}] (+0.0) h irq_softirq_entry: {{ cpu_id = {cpu} }}, {{ pid = 0, tid = 0, procname = "s" }}, {{ vec = 3, name = 1 }}',
            f'[00:00:{i * 0.001 + d:09.6f}] (+0.0) h irq_softirq_exit: {{ cpu_id = {cpu} }}, {{ pid = 0, tid = 0, procname = "s" }}, {{ vec = 3, name = 1 }}')]
    base, fault, flood = runs(9000, 0.000015), runs(9000, 0.00025), runs(20000, 0.00006)
    import io, contextlib
    for f, want in ((fault, "EACH RECEIVED PACKET COSTS"), (base, "NO COSTLIER"), (flood, "NO COSTLIER")):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            report(read(base), read(f), 20)
        assert want in buf.getvalue(), buf.getvalue()
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit()
    if len(sys.argv) != 4:
        sys.exit("usage: netrx_cost.py <baseline_slice> <fault_slice> <secs>")
    report(read(open(sys.argv[1], errors="replace")), read(open(sys.argv[2], errors="replace")), float(sys.argv[3]))
