#!/usr/bin/env python3
"""sweep_t05_summary.py - score the T0.5 sweep (sweep_t05.sh) of tools 75-99 over all runs.

    python3 sweep_t05_summary.py [sweep_dir] [catalog] [out.tsv]

Per blueprint: own fault runs found, own healthy twins that fired, and every OTHER run that fired (a false alarm),
grouped by problem and campaign. A tool output with no VERDICT line is counted as an error.
"""
import csv
import os
import sys
from collections import Counter, defaultdict

W = sys.argv[1] if len(sys.argv) > 1 else "/scratch/yuvraj17/stratatrace/work/sweep_t05"
CAT = sys.argv[2] if len(sys.argv) > 2 else "/scratch/yuvraj17/stratatrace/repo/dataset/catalog/runs.csv"
OUT = sys.argv[3] if len(sys.argv) > 3 else None
BP = [("75", "sem_leak", "SEMAPHORE SETS ARE USED UP"), ("76", "inotify_limit", "INOTIFY WATCHES ARE USED UP"),
      ("77", "disk_read_errors", "READS FAIL WITH I/O ERRORS"), ("78", "stale_lock", "A LOCK FILE IS ALREADY THERE"),
      ("79", "accept_herd", "AN ACCEPT HERD"), ("80", "udp_drops", "UDP DATAGRAMS ARE DROPPED"),
      ("81", "ptrace_attached", "A TRACER IS ATTACHED"), ("82", "trim_storm", "MEMORY IS HANDED BACK"),
      ("83", "mem_high", "THROTTLED BY ITS MEMORY GROUP"), ("84", "slab_growth", "NEGATIVE LOOKUPS FILL"),
      ("85", "flock_contention", "WORKERS QUEUE FOR A FILE LOCK"), ("86", "slow_log_volume", "SYNCHRONOUS WRITES WAIT"),
      ("87", "slow_network_fs", "FILE CALLS WAIT ON A SLOW"), ("88", "timer_slack", "TIMERS FIRE LATE"),
      ("89", "kernel_hot_path", "EACH RECEIVED PACKET COSTS"), ("90", "softirq_storm", "A PACKET FLOOD KEEPS"),
      ("91", "signal_kill", "A PROGRAM IS KILLED BY ANOTHER"), ("92", "crash_signal", "A PROGRAM CRASHES ON ITS OWN"),
      ("93", "orphan_procs", "BUSY PROCESSES ARE LEFT BEHIND"), ("94", "stuck_call", "THREADS ARE STUCK"),
      ("95", "cache_stampede", "BACKEND CALLS COME IN STAMPEDES"), ("96", "poison_message", "A CONSUMER REPEATS"),
      ("97", "audit_overhead", "THE AUDIT SYSTEM LOGS"), ("98", "slow_memory_leak", "A PROCESS KEEPS TAKING MEMORY"),
      ("99", "short_timeout", "A CLIENT'S WAITS END BY TIMEOUT")]
runs = {r["run_id"]: r for r in csv.DictReader(open(CAT))}
out_dir = os.path.join(W, "out")
done = sorted(d for d in os.listdir(out_dir) if os.path.exists(os.path.join(out_dir, d, ".done")))
failed = [d for d in done if os.path.exists(os.path.join(out_dir, d, "FAILED"))]
print(f"runs in catalog {len(runs)}, swept {len(done)}, slice failures {len(failed)}")
for d in failed[:8]:
    print("   failed:", d, open(os.path.join(out_dir, d, "FAILED")).read().strip()[:120])
rows = []
for bp, prob, fire in BP:
    own_n = own_hit = h_n = h_hit = err = 0
    other = defaultdict(list)
    for d in done:
        if d in failed or d not in runs:
            continue
        r = runs[d]
        p = os.path.join(out_dir, d, bp + ".out")
        v = [l for l in open(p, errors="replace")] if os.path.exists(p) else []
        v = [l for l in v if l.startswith("VERDICT")]
        if not v:
            err += 1; continue
        hit = fire in v[-1]
        if r["problem"] == prob and r["mode"] == "fault":
            own_n += 1; own_hit += hit
        elif r["problem"] == prob:
            h_n += 1; h_hit += hit
        elif hit:
            other[(r["problem"] or "normal", r["campaign"])].append((d, v[-1][9:].strip()))
        rows.append((bp, prob, d, r["problem"], r["mode"], r["campaign"], int(hit), v[-1][9:].strip()))
    n_other = sum(len(x) for x in other.values())
    print(f"\n== {bp} {prob}: own {own_hit}/{own_n}, healthy fired {h_hit}/{h_n}, OTHER runs fired {n_other}, no verdict {err}")
    for (p, c), lst in sorted(other.items(), key=lambda kv: -len(kv[1])):
        print(f"   {len(lst):>3}  {p} ({c})   e.g. {lst[0][0]}: {lst[0][1][:150]}")
if OUT:
    with open(OUT, "w", newline="") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(["blueprint", "own_problem", "run_id", "problem", "mode", "campaign", "fired", "verdict"])
        w.writerows(rows)
