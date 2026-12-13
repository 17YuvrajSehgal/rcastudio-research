#!/usr/bin/env python3
# tracer.py - find a process stopped at every system call by a tracer attached through ptrace (strace, a debugger).
#
# A tracer attached with ptrace (PTRACE_SYSCALL, as strace does) makes the kernel stop the traced thread at the
# entry and the exit of EVERY system call and hand control to the tracer, which reads the registers (ptrace,
# process_vm_readv) and lets it go on. Every call of the traced program then costs two stops and several switches
# to the tracer and back. Seen from the trace: one process making ptrace calls at a high rate, naming the tracee.
#
# Per process seen in the baseline:
#   ptrace calls   syscall_entry_ptrace it made, now and before, and the pid it named most (the tracee)
#
# Usage:
#   python3 tracer.py <baseline_slice.txt> <fault_slice.txt> <slice_seconds>
#   python3 tracer.py --selftest
#   both slices: extract_slice.sh TRACE DAY HH:MM:SS 20 out.txt 'syscall_entry_ptrace|sched_switch'
import re
import sys
from collections import Counter, defaultdict

MIN_CALLS = 1000   # ptrace calls by one tracer in the slice (50 a second: a syscall tracer, not a one-off attach)
MAX_BASE = 10      # ... and at most this many in the baseline (not traced before)
# Bars set 13-12-2026 from the mechanism, before any labelled run was tested (T0.5; the first look of one C run
# showed ptrace 0 -> 163,276 calls in 20 s).
LINE = re.compile(r'^\[[\d:.]+\] \([^)]*\) \S+ syscall_entry_ptrace: \{ cpu_id = \d+ \}, \{ pid = (\d+), tid = \d+, '
                  r'procname = "([^"]*)".*?\{ request = (-?\d+), pid = (-?\d+)')
ANY = re.compile(r'\{ pid = (\d+), tid = \d+, procname = "([^"]*)"')


def read(lines):
    calls, target, names = Counter(), defaultdict(Counter), {}
    for line in lines:
        m = LINE.match(line)
        if m:
            pid, name, _, tpid = m.groups()
            calls[pid] += 1; target[pid][tpid] += 1; names[pid] = name
            continue
        a = ANY.search(line)
        if a:
            names[a.group(1)] = a.group(2)
    return calls, target, names


def report(b, f, secs):
    bcalls, _, bnames = b
    fcalls, ftarget, fnames = f
    rows = sorted(((n, p, fnames.get(p, "?"), bcalls[p]) for p, n in fcalls.items()), reverse=True)
    print(f"{'pid':>8} {'tracer':16} {'ptrace calls':>12} {'before':>7}  most-named tracee")
    for n, p, name, bn in rows[:8]:
        t, tn = ftarget[p].most_common(1)[0]
        print(f"{p:>8} {name[:16]:16} {n:>12} {bn:>7}  pid {t} ({fnames.get(t, '?')}, {tn} calls)")
    hit = [r for r in rows if r[0] >= MIN_CALLS and r[3] <= MAX_BASE]
    if hit:
        n, p, name, bn = hit[0]
        t, tn = ftarget[p].most_common(1)[0]
        print(f"VERDICT: A TRACER IS ATTACHED: {name} (pid {p}) made {n} ptrace calls in {secs:g} s ({bn} before), "
              f"{tn} of them on pid {t} ({fnames.get(t, '?')}): that process is stopped at every system call")
    elif rows:
        n, p, name, bn = rows[0]
        print(f"VERDICT: NO TRACER ATTACHED (most: {name} (pid {p}) {n} ptrace calls, {bn} before; the bars are {MIN_CALLS} "
              f"in the slice and at most {MAX_BASE} before)")
    else:
        print("VERDICT: NO TRACER ATTACHED (no ptrace calls)")


def selftest():
    def en(t, pid=20, tpid=10):
        return (f'[00:00:{t:09.6f}] (+0.0) h syscall_entry_ptrace: {{ cpu_id = 0 }}, {{ pid = {pid}, tid = {pid}, '
                f'procname = "strace" }}, {{ request = 24, pid = {tpid}, addr = 0, data = 0 }}')
    other = '[00:00:01.000000] (+0.0) h sched_switch: { cpu_id = 0 }, { pid = 10, tid = 10, procname = "svc" }, { x = 1 }'
    fault = [en(i * 0.001) for i in range(2000)] + [other]
    import io, contextlib
    for f, want in ((fault, "A TRACER IS ATTACHED"), ([other], "NO TRACER ATTACHED")):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            report(read([other]), read(f), 20)
        assert want in buf.getvalue(), buf.getvalue()
    print("selftest OK")


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest(); sys.exit()
    if len(sys.argv) != 4:
        sys.exit("usage: tracer.py <baseline_slice> <fault_slice> <secs>")
    report(read(open(sys.argv[1], errors="replace")), read(open(sys.argv[2], errors="replace")), float(sys.argv[3]))
