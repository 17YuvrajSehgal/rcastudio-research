# T0.5 first look: what each new problem changes in the kernel trace (METHOD.md step 2)

13-12-2026. One C fault run per problem (r1), 20 s from injection-40 s vs 20 s from injection+30 s, every event.
Made by `Blueprint/eval/t0_5/firstlook_all.sh` and `firstlook.py` on Trillium; the 29 outputs are in
`/scratch/yuvraj17/stratatrace/results/t0_5/firstlook/`. Counts are for 20 s. "target" = the test program's
processes (`svc_c`, or `crashloop_c`, `cpustarve_c`, `slowcons_c`). This is one run per problem: it shows where the
signal is, it does not set a bar.

**A leak to keep out of every tool:** the test program checks its fault flag file every 100 ms. With the fault on,
that check succeeds, so `openat -2` falls from 200 to 0 and 200 `read`/`newfstat`/`close` calls appear. This names
the fault, not the problem; no tool may use it (the agent's leak guard already masks `/dev/shm/v4_*`).

## From the partner's tickets (T0.1)

| problem | what changes (before -> during) | tool idea | concern |
|---|---|---|---|
| stuck_call (fifo, child) | the program's network calls stop: sendto/recvfrom 16,000 -> 0, its scheduling 24,000 -> 200 | a thread whose last event is a call entry with no exit, while it was busy before | the stuck call began before the slice: the tool must look back for the entry |
| slow_network_fs | the program's work falls to x0.4 (16,000 -> 6,207 sends) | time inside file calls on an NFS mount, per thread | NFS calls are not in the top rows here; check which calls wait |
| signal_kill | a restart loop: 20 execs in 20 s, start-up calls (mmap, brk, mprotect) new; `clock_nanosleep -516` (interrupted) 0 -> 19 | process deaths by signal from another process + execs of the same program | crash_signal looks similar: tell apart by the sender (another process vs the kernel) |
| crash_signal | start-up calls of a restarted program new (~216 opens), `access -2` 200 -> 9 | deaths by a fatal signal raised by the process itself, then restarts | as above |
| stale_lock | `openat -17` (EEXIST) 0 -> 7,917; the program's sends 16,000 -> 0 | create-exclusive failing again and again on the same path | - |
| orphan_procs | host CPU time x3.6; the program's wake-ups 46 -> 14,875 | busy processes whose parent is gone (reparented), growing in number | needs the process tree (fork/exit) |
| sem_leak | `semget -28` (ENOSPC) 0 -> 800; `semctl` 800 -> 0 | semget failing with ENOSPC | - |
| audit_overhead | host-wide: sched_switch x27, recvfrom x69 (the audit daemon reading) | an audit reader's activity growing with every system call on the host | the program itself barely changes; kernel-only |
| svc_mem_cap (oom-kill) | memcg reclaim 0 -> 1.1 M events (45 k in the program) | blueprint 4 exists: test it on these runs | - |

## T0.8

| problem | what changes (before -> during) | tool idea | concern |
|---|---|---|---|
| B1 slow_memory_leak | almost nothing in 20 s | memory growth over a long window (brk/mmap without munmap, page faults) | needs a longer slice: the leak is 1 MB/s for 600 s |
| J2 trim_storm | the program's `madvise` 0 -> 8,000 (one per request); hrtimer expiries 26 -> 6,977 | madvise(DONTNEED) per request from a process that did none before | - |
| J3 mem_high | memcg LRU shrink/isolate 0 -> 73,474 in the program; its scheduling x0.1 | the program's own threads in memcg reclaim | - |
| J4 direct_reclaim | nothing on GCP (as known: calibration failed) | - | no blueprint from GCP data; local pilots only |
| B7 slab_growth | the program's `newfstatat -2` 0 -> 4.2 M; getpid 4.2 M | a huge rate of failed name lookups (negative dentries) | strong in the trace even though the sampler check was weak |
| A6 timer_slack | the program's timer and sleep events x0.2 (2,000 -> 398 sleeps) | timer expiry later than requested | needs the hrtimer fields (expires vs now) |
| C6 slow_log_volume | the program's scheduling x0.1, host idle x0.3 | write calls of the program taking long (D state) | check the write calls directly |
| C8 disk_read_errors | the program's `pread64 -5` (EIO) 0 -> 3,473; bio x7.9 | read calls failing with EIO | - |
| E4 cache_stampede | the program's timers and network events 1 -> 5,071 (new) | bursts of outgoing calls | check the burst shape |
| E9 poison_message | host `write` 1,532 -> 41,240; futex x0.3 | the same error write again and again | the writes are not under the target name: find the writer |
| E14 wrong_results | nothing apart from the flag poll | control: every tool should stay quiet | - |
| H1 kernel_hot_path | softirq counts only x1.3 | time in network softirq per packet (entry -> exit) | counts are not enough; needs durations |
| A5 softirq_storm | host softirq x10, hrtimer x11 | host softirq time per CPU, on the program's CPU | - |
| J5 accept_herd | the program's `accept -11` (EAGAIN) 210 -> 15,876; wake-ups x136 | failed accepts per new connection | - |
| J6 inotify_limit | `inotify_add_watch -28` 0 -> 800; rm_watch 800 -> 0 | add_watch failing with ENOSPC | - |
| J7 udp_drops | `udp_fail_queue_rcv_skb` 0 -> 386 | datagrams dropped at the socket | - |
| J8 ptrace_attached | `ptrace` 0 -> 163,276 (host), signals to the program 0 -> 81,638 | a tracer stopping the program at each call | - |
| J9 flock_contention | `flock` calls 16,000 -> 7,316; the program's work x0.5 | time waiting inside flock per thread | - |

## Order of work

Strong, direct signals first (one failing call or one new event type): sem_leak, inotify_limit, disk_read_errors,
stale_lock, accept_herd, udp_drops, ptrace_attached, trim_storm, mem_high, slab_growth. Then the ones needing
durations or a process tree: flock_contention, slow_log_volume, slow_network_fs, timer_slack, kernel_hot_path,
softirq_storm, signal_kill, crash_signal, orphan_procs, stuck_call, cache_stampede, poison_message, audit_overhead.
Last, the long-window one: slow_memory_leak. Blueprint 4 is tested on the oom-kill runs.
