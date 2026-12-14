#!/usr/bin/env python3
# stuck_calls.py - find a working program whose threads went into one system call and never came back (a call
# waiting forever on a local object: a FIFO no one writes, a child that never exits, a pipe no one closes).
#
# Some calls block until another party acts: opening a FIFO for reading waits for a writer, wait4/waitid waits for
# a child to exit, read on a pipe waits for data or its close. If that party never comes, the call never returns:
# the thread is gone for good, and a pool of workers that all reach it stops serving. Seen from the trace: the call's
# entry with no exit, for many seconds, in several threads of a process that was working until then.
# Not counted: calls that are how a program normally IDLES (futex, epoll/poll/select, sleeps, accept, signal waits);
# a lock that is never released is a deadlock (blueprint 14). Not counted either: waits for a network peer
# (recvfrom/recvmsg/recv); an unanswering remote service is blueprint 15.
#
# In ONE long slice that starts before the program stopped (60 s or more):
#   hung      per process and call: threads whose last event is that call's entry, more than MIN_HUNG_S before the
#             end of the slice
#   working   the process's calls in the slice before its first hung call
#
# Usage:
#   python3 stuck_calls.py <long_slice.txt> <slice_seconds>
#   python3 stuck_calls.py --selftest
#   slice: extract_slice.sh TRACE DAY HH:MM:SS 60 out.txt 'syscall_(entry|exit)_'
import re
import sys
from collections import Counter, defaultdict

MIN_HUNG_S = 10.0     # a call entered at least this long before the slice ends, with no exit
MIN_THREADS = 2       # threads of one process hung in the same call
MIN_WORK = 500        # calls the process made in the slice before its first hung call (it was working)
MAX_WORK_AFTER = 0.2  # ... and its call rate after the first hang is at most this share of the rate before
IDLE = {"futex", "epoll_wait", "epoll_pwait", "epoll_pwait2", "poll", "ppoll", "select", "pselect6", "nanosleep",
        "clock_nanosleep", "pause", "rt_sigsuspend", "rt_sigtimedwait", "io_getevents", "io_uring_enter", "accept",
        "accept4", "exit", "exit_group", "rt_sigreturn", "execve", "recvfrom", "recvmsg", "recv", "recvmmsg"}
# Bars set 13-12-2026 from the mechanism, before any tool run on labelled runs (T0.5; on fault run 1 of each language
# 4 worker threads hung in openat (FIFO) or wait4/waitid (child) for 30+ s; Java in read; Node's libuv pool threads
# were born at the injection with 12-16 calls each, so the "working" test is per process, not per thread).
# Rule history (13-12-2026, calibration on the 419 new runs):
#   - stale_lock java r1-r3 fired: 4 client threads hung in read on their SOCKETS for 40 s, waiting for a server that
#     was itself retrying a stale lock (a wait on a peer). A socket carries a conversation (the process writes to the
#     same fd); a FIFO or pipe goes one way. A hung read/readv/pread64 on an fd the process also wrote to in the
#     slice is not counted.
#   - 14-12-2026, sweep of all 1498 runs: svc_net trainticket r3, r? fired on dockerd (2 threads in waitid for its
#     children, which run for long on purpose) while dockerd went on working. A call that never returns stops the
#     work of the process (the own runs: 16,000 calls in 20 s before, a few hundred after): the process's call rate
#     after the first hang must fall to at most MAX_WORK_AFTER of its rate before.
LINE = re.compile(r'^\[(\d\d):(\d\d):([\d.]+)\] \([^)]*\) \S+ syscall_(entry|exit)_(\w+): \{ cpu_id = \d+ \}, '
                  r'\{ pid = (\d+), tid = (\d+), procname = "([^"]*)"')
FD = re.compile(r'\{ fd = (\d+)')
READS = {"read", "readv", "pread64"}
WRITES = {"write", "writev", "pwrite64", "sendto", "sendmsg"}


def read(lines):
    last, pname, calls_at, wrote = {}, {}, defaultdict(list), defaultdict(set)
    t_end, day, prev = 0.0, 0.0, 0.0
    for line in lines:
        m = LINE.match(line)
        if not m:
            continue
        t = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) + day
        if t < prev - 43200:
            day += 86400; t += 86400
        prev = t_end = t
        kind, sc, pid, tid, name = m.group(4), m.group(5), m.group(6), m.group(7), m.group(8)
        fd = FD.search(line) if kind == "entry" and (sc in READS or sc in WRITES) else None
        last[tid] = (kind, sc, t, pid, fd.group(1) if fd else None); pname[pid] = name
        if kind == "entry":
            calls_at[pid].append(t)
            if fd and sc in WRITES:
                wrote[pid].add(fd.group(1))
    return last, pname, calls_at, t_end, wrote


def report(sl, secs):
    last, pname, calls_at, t_end, wrote = sl
    hung = defaultdict(list)
    for tid, (kind, sc, t, pid, fd) in last.items():
        if sc in READS and fd is not None and fd in wrote[pid]:
            continue                                  # a conversation with a peer (socket), not a local object
        if kind == "entry" and sc not in IDLE and t_end - t >= MIN_HUNG_S:
            hung[(pid, sc)].append(t)
    rows = []
    for (pid, sc), ts in hung.items():
        first = min(ts)
        work = sum(1 for x in calls_at[pid] if x < first)
        t0 = min(calls_at[pid]) if calls_at[pid] else first
        before = work / max(first - t0, 1.0); after = sum(1 for x in calls_at[pid] if x >= first) / max(t_end - first, 1.0)
        rows.append((len(ts), pid, pname.get(pid, "?"), sc, t_end - first, work, after / max(before, 1e-9)))
    rows.sort(key=lambda r: (r[0], r[5]), reverse=True)
    print(f"{'pid':>8} {'process':16} {'call':14} {'threads hung':>12} {'longest s':>9} {'calls before':>12} {'rate after':>10}")
    for k, pid, name, sc, longest, work, ratio in rows[:8]:
        print(f"{pid:>8} {name[:16]:16} {sc:14} {k:>12} {longest:>9.1f} {work:>12} {ratio:>10.0%}")
    hit = [r for r in rows if r[0] >= MIN_THREADS and r[5] >= MIN_WORK and r[6] <= MAX_WORK_AFTER]
    if hit:
        k, pid, name, sc, longest, work, ratio = hit[0]
        print(f"VERDICT: THREADS ARE STUCK IN A CALL THAT NEVER RETURNS: {k} threads of {name} (pid {pid}) entered {sc} and "
              f"did not come back, the first {longest:.0f} s before the end of the slice; the process had made {work} calls "
              f"before (it was working) and its calls fell to {ratio:.0%} of their rate")
    elif rows:
        k, pid, name, sc, longest, work, ratio = rows[0]
        print(f"VERDICT: NO STUCK CALLS (most: {k} thread(s) of {name} (pid {pid}) in {sc} for {longest:.0f} s, {work} calls before; "
              f"call rate after the hang {ratio:.0%} of before; the bars are {MIN_THREADS} threads in one call for {MIN_HUNG_S:g}+ s, "
              f"{MIN_WORK} calls before, rate after at most {MAX_WORK_AFTER:.0%})")
    else:
        print(f"VERDICT: NO STUCK CALLS (no thread in a non-idle call for {MIN_HUNG_S:g}+ s)")


def selftest():
    def ev(t, kind, sc, tid, pid=10):
        return (f'[00:00:{t:09.6f}] (+0.0) h syscall_{kind}_{sc}: {{ cpu_id = 0 }}, {{ pid = {pid}, tid = {tid}, '
                f'procname = "svc" }}, {{ x = 0 }}')
    work = [x for i in range(600) for x in (ev(i * 0.01, "entry", "sendto", 11), ev(i * 0.01 + 0.001, "exit", "sendto", 11))]
    stuck = work + [ev(7, "entry", "openat", 20 + k) for k in range(4)] + [ev(59, "entry", "clock_nanosleep", 11)]
    idle = work + [ev(7, "entry", "epoll_wait", 20 + k) for k in range(4)] + [ev(59, "entry", "clock_nanosleep", 11)]
    import io, contextlib
    for f, want in ((stuck, "THREADS ARE STUCK"), (idle, "NO STUCK CALLS")):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            report(read(f), 60)
        assert want in buf.getvalue(), buf.getvalue()
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit()
    if len(sys.argv) != 3:
        sys.exit("usage: stuck_calls.py <long_slice> <secs>")
    report(read(open(sys.argv[1], errors="replace")), float(sys.argv[2]))
