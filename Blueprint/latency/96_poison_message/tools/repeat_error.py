#!/usr/bin/env python3
# repeat_error.py - find a consumer stuck on one bad message: the same failure handled and written again and again.
#
# A queue consumer that cannot process one item (a "poison message": malformed data, a bug for that input) and puts
# it back at the head of the queue takes the same item again at once, fails the same way, and logs the same error,
# without end. The other items wait behind it. Seen from the kernel: one thread of the consumer writes small, equal
# lines at a high rate it never had before; the writes are all the same size because they are the same line.
#
# Per process seen in the baseline, per thread:
#   writes     write calls of that thread (fd and byte count), now and before; the share of its writes with the
#              most common byte count
#
# Usage:
#   python3 repeat_error.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   python3 repeat_error.py --selftest
#   both slices: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt 'syscall_entry_write|sched_switch'
#   (sched_switch names every process that ran, so a process that existed before but made none of the counted
#   calls still counts as seen in the baseline; added 13-12-2026 after tools 82, 98 and 99 missed their own program)
import re
import sys
from collections import Counter, defaultdict

MIN_WRITES = 2000    # writes of one thread in the slice (100 a second)
MIN_RISE = 20.0      # ... this many times its process's write rate before
MIN_SAME = 0.9       # ... and at least this share of them the same size (the same line again)
MIN_LINE = 16        # bytes: a message line, not a 1-byte wake-up write
# Rule history: 14-12-2026, sweep of all 1498 runs: lock_contention go r1-r3 and slow_consumer go r1-r2 fired on
# 1-byte writes to fd 5 (the Go runtime waking its network poller), the same size every time; a logged failure is a
# text line (91-96 bytes on the own runs): writes shorter than MIN_LINE are not counted.
# Bars set 13-12-2026 from the mechanism, before any tool run on labelled runs (T0.5; probe.py on fault run 1 showed
# the consumer thread's writes 0 -> 19,886 in 20 s).
LINE = re.compile(r'^\[[\d:.]+\] \([^)]*\) \S+ syscall_entry_write: \{ cpu_id = \d+ \}, \{ pid = (\d+), tid = (\d+), '
                  r'procname = "([^"]*)".*?\{ fd = (\d+), buf = \d+, count = (\d+)')
ANY = re.compile(r'\{ pid = (\d+), tid = \d+, procname = "([^"]*)"')


def read(lines):
    by_tid, sizes, pidw, owner, names = Counter(), defaultdict(Counter), Counter(), {}, {}
    for line in lines:
        m = LINE.match(line)
        if m:
            pid, tid, name, fd, cnt = m.groups()
            if int(cnt) < MIN_LINE:
                continue
            by_tid[tid] += 1; sizes[tid][(fd, cnt)] += 1; pidw[pid] += 1; owner[tid] = pid; names[tid] = name
            names.setdefault(pid, name)
            continue
        a = ANY.search(line)
        if a:
            names.setdefault(a.group(1), a.group(2))
    return by_tid, sizes, pidw, owner, names


def report(b, f, secs):
    _, _, bpw, _, bnames = b
    ft, fsz, _, fown, fnames = f
    rows = []
    for tid, n in ft.items():
        pid = fown[tid]
        if pid not in bnames:
            continue
        (fd, cnt), top = fsz[tid].most_common(1)[0]
        rows.append((n / max(bpw[pid], 1), tid, pid, fnames[tid], fnames.get(pid, "?"), n, bpw[pid], top / n, fd, cnt))
    rows.sort(reverse=True)
    print(f"{'tid':>8} {'thread':16} {'process':16} {'writes':>7} {'proc before':>11} {'same size':>9}  fd, bytes")
    for rise, tid, pid, tn, pn, n, bn, same, fd, cnt in rows[:8]:
        print(f"{tid:>8} {tn[:16]:16} {pn[:16]:16} {n:>7} {bn:>11} {same:>9.0%}  {fd}, {cnt}")
    hit = [r for r in rows if r[5] >= MIN_WRITES and r[0] >= MIN_RISE and r[7] >= MIN_SAME]
    if hit:
        rise, tid, pid, tn, pn, n, bn, same, fd, cnt = hit[0]
        print(f"VERDICT: A CONSUMER REPEATS THE SAME FAILURE: thread {tn} (tid {tid}) of {pn} (pid {pid}) wrote {n} times in "
              f"{secs:g} s, {same:.0%} of them the same {cnt} bytes to fd {fd} (the process wrote {bn} times before)")
    elif rows:
        rise, tid, pid, tn, pn, n, bn, same, fd, cnt = rows[0]
        print(f"VERDICT: NO REPEATED FAILURE (most: {tn} of {pn} {n} writes, {same:.0%} the same size, process {bn} before; the "
              f"bars are {MIN_WRITES} writes, x{MIN_RISE:g} the process's rate before, {MIN_SAME:.0%} the same size)")
    else:
        print("VERDICT: NO REPEATED FAILURE (no writes by a process seen in the baseline)")


def selftest():
    def w(i, tid=11, cnt=42, name="consumer"):
        return (f'[00:00:{i * 0.001:09.6f}] (+0.0) h syscall_entry_write: {{ cpu_id = 0 }}, {{ pid = 10, tid = {tid}, '
                f'procname = "{name}" }}, {{ fd = 2, buf = 1, count = {cnt} }}')
    base = [w(i, 10, 30 + i % 50, "svc") for i in range(20)]
    fault = base + [w(i) for i in range(5000)]
    noisy = base + [w(i, 11, 30 + i % 50) for i in range(5000)]
    import io, contextlib
    for f, want in ((fault, "A CONSUMER REPEATS"), (base, "NO REPEATED"), (noisy, "NO REPEATED")):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            report(read(base), read(f), 20)
        assert want in buf.getvalue(), buf.getvalue()
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit()
    if len(sys.argv) != 4:
        sys.exit("usage: repeat_error.py <baseline_slice> <fault_slice> <secs>")
    report(read(open(sys.argv[1], errors="replace")), read(open(sys.argv[2], errors="replace")), float(sys.argv[3]))
