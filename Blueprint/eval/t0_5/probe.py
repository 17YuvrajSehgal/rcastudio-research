#!/usr/bin/env python3
"""probe.py - T0.5 analysis helper (not a blueprint tool): one measurement per mode on one slice, to see the signal
before a tool's bars are set.

    python3 probe.py <mode> <slice.txt> [arg]
modes:
  timerlate <comm prefix>   lateness of the process's hrtimers: expiry time minus the soft expiry it asked for (ms)
  softirq                    softirq time per vector (entry -> exit on the same CPU), total s and mean us
  writers                    write calls per process name (top 8)
  procs                      events per process name (top 10)
  signals                    signal_generate: signal, sender name -> target name, code, count (top 12)
  forks                      fork/exit/exec counts per process name, and children whose parent exited in the slice
"""
import re
import sys
from collections import Counter, defaultdict

mode, path = sys.argv[1], sys.argv[2]
arg = sys.argv[3] if len(sys.argv) > 3 else ""
HEAD = re.compile(r'^\[(\d\d):(\d\d):([\d.]+)\] \([^)]*\) \S+ (\w+): \{ cpu_id = (\d+) \}, \{ pid = (\d+), tid = (\d+), '
                  r'procname = "([^"]*)"')


def lines():
    for line in open(path, errors="replace"):
        m = HEAD.match(line)
        if m:
            t = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
            yield t, m.group(4), m.group(5), m.group(6), m.group(7), m.group(8), line


if mode == "timerlate":
    soft, late = {}, []
    for t, ev, cpu, pid, tid, name, line in lines():
        if ev == "timer_hrtimer_start" and name.startswith(arg):
            h = re.search(r"hrtimer = (\w+).*?softexpires = (\d+)", line)
            if h:
                soft[h.group(1)] = int(h.group(2))
        elif ev == "timer_hrtimer_expire_entry":
            h = re.search(r"hrtimer = (\w+), now = (\d+)", line)
            if h and h.group(1) in soft:
                late.append((int(h.group(2)) - soft.pop(h.group(1))) / 1e6)
    late.sort()
    if late:
        print(f"timers {len(late)}  lateness ms: median {late[len(late) // 2]:.3f}  p90 {late[int(len(late) * .9)]:.3f}  "
              f"p99 {late[int(len(late) * .99)]:.3f}  max {late[-1]:.3f}")
    else:
        print("no matched timers")
elif mode == "softirq":
    pend, tot, n = {}, defaultdict(float), Counter()
    for t, ev, cpu, pid, tid, name, line in lines():
        if ev in ("irq_softirq_entry", "irq_softirq_exit"):
            v = re.search(r"vec = (\d+)", line).group(1)
            if ev.endswith("entry"):
                pend[(cpu, v)] = t
            elif (cpu, v) in pend:
                tot[v] += t - pend.pop((cpu, v)); n[v] += 1
    for v in sorted(tot, key=lambda k: -tot[k]):
        print(f"vec {v:>2}: {n[v]:>8} runs, total {tot[v]:8.3f} s, mean {tot[v] / n[v] * 1e6:8.1f} us")
elif mode in ("writers", "procs"):
    c = Counter()
    for t, ev, cpu, pid, tid, name, line in lines():
        if mode == "procs" or ev == "syscall_entry_write":
            c[name] += 1
    for k, v in c.most_common(10 if mode == "procs" else 8):
        print(f"{v:>9} {k}")
elif mode == "signals":
    c = Counter()
    for t, ev, cpu, pid, tid, name, line in lines():
        if ev == "signal_generate":
            s = re.search(r'sig = (\d+), errno = -?\d+, code = (-?\d+), comm = "([^"]*)"', line)
            if s:
                c[(s.group(1), name, s.group(3), s.group(2))] += 1
    for (sig, snd, tgt, code), v in c.most_common(12):
        print(f"{v:>7}  sig {sig:>2}  {snd} -> {tgt}  code {code}")
elif mode == "forks":
    fork, exit_, exe, parent, dead = Counter(), Counter(), Counter(), {}, set()
    for t, ev, cpu, pid, tid, name, line in lines():
        if ev == "sched_process_fork":
            ch = re.search(r'child_comm = "([^"]*)", child_tid = (\d+)', line)
            pp = re.search(r"parent_pid = (\d+)", line)
            if ch and pp:
                fork[name] += 1; parent[ch.group(2)] = (pp.group(1), ch.group(1))
        elif ev == "sched_process_exit":
            exit_[name] += 1; dead.add(pid)
        elif ev == "sched_process_exec":
            exe[name] += 1
    print("forks", fork.most_common(5)); print("exits", exit_.most_common(5)); print("execs", exe.most_common(5))
    orph = Counter(c for k, (p, c) in parent.items() if p in dead and k not in dead)
    print("children alive whose parent exited in the slice:", orph.most_common(5))
