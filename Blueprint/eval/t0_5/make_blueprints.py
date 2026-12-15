#!/usr/bin/env python3
"""make_blueprints.py - write blueprint.yaml for the 25 T0.5 blueprints (75-99) in the format of blueprint 74, then
render BLUEPRINT.md (bp_render.py) and RESULTS.md. The status and measured lines come from the calibration tables
(calibrate.py output, one .tsv per tool), so every number in the yaml traces to a file.

    python3 make_blueprints.py <calib_dir> <sweep.tsv>[,<sweep_after_fix.tsv>...]      run from the repo root

The numbers come from the sweep tables (sweep_t05_summary.py output: every run of the dataset, the same slices as the
calibration); a later table replaces an earlier one for the tools it holds (a re-sweep after a fix). The calibration
tables give only the reversed test (the suspect slice used as the baseline), which the sweep does not run.
"""
import csv
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict

import yaml

CALIB = sys.argv[1]
SWEEP = {}
for _t in sys.argv[2].split(","):
    for _r in csv.DictReader(open(_t, encoding="utf-8"), delimiter="\t"):
        SWEEP[(_r["blueprint"], _r["run_id"])] = _r
CHANGED = {94, 95, 96, 98}   # tools changed after the first sweep: their reversed test is from before the change

# id: folder, tool, problem, title, class, confirms, when, background, lookalikes, EV, yes, no, fix, does
BP = {
 75: ("75_sem_leak", "sem_fail.py", "sem_leak", "a program cannot get a System V semaphore set because the host's limit is used up (semaphore leak)",
      "Kernel resources (IPC)", "Semaphore sets are created and never removed, so the host's limit (kernel.sem SEMMNI) is used up and semget fails with ENOSPC for every new caller.",
      "A program fails to start work that needs a semaphore or shared lock, with 'no space left on device' although the disk is fine.",
      "`sem_fail.py` counts, per process seen in the baseline, semget calls failing with ENOSPC (-28), now and before.",
      "A full disk (blueprint 73 for inodes): there writes or creates fail with ENOSPC, not semget.\nAn inotify limit (blueprint 76): the same error, from inotify_add_watch.",
      "syscall_exit_(semget|semctl)|sched_switch", "SEMAPHORE SETS ARE USED UP", "NO SEMAPHORE LIMIT HIT",
      "Remove the leaked sets (ipcs -s, ipcrm); fix the program to remove its sets (semctl IPC_RMID); raise kernel.sem only as a stopgap.",
      "Per process, semget calls failing with ENOSPC now and before; the verdict"),
 76: ("76_inotify_limit", "watch_fail.py", "inotify_limit", "a program cannot add an inotify watch because the user's watch limit is used up",
      "Kernel resources (file watches)", "Inotify watches are added and never removed, so the user's limit (fs.inotify.max_user_watches) is used up and inotify_add_watch fails with ENOSPC.",
      "File watching (config reload, hot reload, log tailing, a file sync) stops working with 'no space left on device' while the disk is fine.",
      "`watch_fail.py` counts, per process seen in the baseline, inotify_add_watch calls failing with ENOSPC (-28), now and before.",
      "A semaphore limit (blueprint 75): the same error, from semget.\nA full disk (blueprint 73): creates and writes fail, not inotify_add_watch.",
      "syscall_exit_(inotify_add_watch|inotify_rm_watch)|sched_switch", "INOTIFY WATCHES ARE USED UP", "NO INOTIFY LIMIT HIT",
      "Find the process holding the watches (/proc/*/fdinfo) and fix it to remove them; raise fs.inotify.max_user_watches only as a stopgap.",
      "Per process, inotify_add_watch calls failing with ENOSPC now and before; the verdict"),
 77: ("77_disk_read_errors", "read_eio.py", "disk_read_errors", "reads fail with I/O errors because the device returns errors for some blocks",
      "Storage (device)", "The device returns errors for some blocks (bad sectors, a failing disk, a broken volume), so reads of those offsets fail with EIO.",
      "A program reports read errors or corrupt data for some files or offsets, while other reads work.",
      "`read_eio.py` counts, per process seen in the baseline, read calls (read, pread64, readv) failing with EIO (-5), now and before.",
      "A slow device (blueprint 65): reads succeed but take long.\nA full or frozen file system (blueprints 58, 73): writes and creates fail, not reads.",
      "syscall_exit_(read|pread64|readv)|sched_switch", "READS FAIL WITH I/O ERRORS", "NO READ I/O ERRORS",
      "Check the device (SMART, dmesg, the volume's health); restore the bad data from a copy; replace the disk.",
      "Per process, read calls failing with EIO now and before; the verdict"),
 78: ("78_stale_lock", "lock_exists.py", "stale_lock", "a lock file is left behind, so every taker keeps failing to create it (stale lock)",
      "Locks (file)", "A lock is taken by creating a file with O_CREAT|O_EXCL; its holder ended without removing it, so every later create fails with EEXIST and the takers wait or give up although no one holds it.",
      "Jobs or workers wait for a lock forever, or report 'lock held', although the process that took it is gone.",
      "`lock_exists.py` counts, per process seen in the baseline, create calls (openat, open, creat, mkdir) failing with EEXIST (-17), now and before.",
      "A mutex held too long or never released (blueprints 14, 25): the wait is in futex or flock, with a holder alive.\nA file lock held too long (blueprint 85): flock calls wait, they do not fail.",
      "syscall_exit_(openat|open|creat|mkdir|mkdirat)|sched_switch", "A LOCK FILE IS ALREADY THERE", "NO STALE LOCK",
      "Remove the stale lock file after checking no process holds it; make the lock carry the holder's pid and check it, or use flock (freed when the holder dies).",
      "Per process, create calls failing with EEXIST now and before; the verdict"),
 79: ("79_accept_herd", "accept_herd.py", "accept_herd", "many workers are woken for every new connection and all but one fail their accept (accept thundering herd)",
      "Network (server)", "Many processes wait on one listening socket without EPOLLEXCLUSIVE (or SO_REUSEPORT); the kernel wakes them all for each connection, one wins and the others get EAGAIN.",
      "A pre-forked server uses much more CPU and context switches than its traffic needs, with no error visible to clients.",
      "`accept_herd.py` counts, per process name, accept calls that took a connection and accept calls failing with EAGAIN (-11), and how many processes failed, now and before.",
      "A listen queue overflow (blueprint 59): connections are dropped, not over-served.\nA CPU limit (blueprint 1): the workers wait to run, they are not woken in vain.",
      "syscall_exit_(accept|accept4)", "AN ACCEPT HERD", "NO ACCEPT HERD",
      "Register the listening socket with EPOLLEXCLUSIVE, or give each worker its own socket with SO_REUSEPORT, or accept in one process.",
      "Per process name, accepts taken and failed with EAGAIN, now and before; the verdict"),
 80: ("80_udp_drops", "udp_drop.py", "udp_drops", "UDP datagrams are dropped at a receiving socket whose receive buffer is full",
      "Network (UDP)", "The receiving socket's buffer (SO_RCVBUF, capped by net.core.rmem_max) is too small for the arrival rate, so the kernel drops datagrams; the sender sees no error.",
      "Messages, metrics or log lines sent over UDP go missing, with no error on either side and nothing slow.",
      "`udp_drop.py` counts udp_fail_queue_rcv_skb events (a datagram dropped at a full socket) per destination port, now and before.",
      "Packet loss on the network (blueprint 7): TCP retransmits, not UDP socket drops.\nA slow consumer (blueprint 64): the queue grows inside the program, nothing is dropped by the kernel.",
      "udp_fail_queue_rcv_skb", "UDP DATAGRAMS ARE DROPPED AT A FULL SOCKET", "NO UDP DROPS",
      "Raise the socket's receive buffer (SO_RCVBUF and net.core.rmem_max); read faster or in batches (recvmmsg); spread the load over more sockets.",
      "Per destination port, datagrams dropped at a full socket now and before; the verdict"),
 81: ("81_ptrace_attached", "tracer.py", "ptrace_attached", "a tracer attached through ptrace stops a program at every system call",
      "Observability side effects", "A tracer (strace, a debugger) attached with ptrace makes the kernel stop the traced program at every system call and hand control to the tracer; every call costs many times more.",
      "A program became many times slower with no change in load, code or resources, maybe after someone debugged it.",
      "`tracer.py` counts, per process, ptrace calls now and before, and the process it names most (the tracee).",
      "An audit rule logging every call (blueprint 97): every call costs more, but nothing stops the program and the audit threads are busy, not a tracer.\nA CPU limit (blueprint 1): the program waits to run, it is not stopped per call.",
      "syscall_entry_ptrace|sched_switch", "A TRACER IS ATTACHED", "NO TRACER ATTACHED",
      "Detach the tracer (end the strace or debugger session); find who attached it.",
      "Per process, ptrace calls now and before and the most-named tracee; the verdict"),
 82: ("82_trim_storm", "trim_rate.py", "trim_storm", "a memory allocator hands freed memory back to the kernel after nearly every request (trim storm)",
      "Memory (allocator)", "The allocator returns freed memory at once (glibc M_TRIM_THRESHOLD 0, a small M_MMAP_THRESHOLD, or an eager runtime): madvise or munmap after each free, and the next request faults the pages in again.",
      "A program's system CPU and page faults are high for its work, its memory stays flat, and nothing else changed.",
      "`trim_rate.py` counts, per process seen in the baseline, madvise and munmap calls now and before, and the share from its 4 busiest threads.",
      "Thread churn (a thread per request): each finished thread's stack is returned, from thousands of threads, not a few.\nMemory pressure (blueprints 67, 83): the kernel reclaims, the program does not hand memory back itself.\nA garbage-collected runtime returning heap after its collections (blueprint 62; a busy Go or Node.js service): the trace looks the same; check whether the returns follow collections or requests.",
      "syscall_entry_(madvise|munmap|brk)|sched_switch", "MEMORY IS HANDED BACK ON EVERY REQUEST", "NO TRIM STORM",
      "Raise the allocator's trim and mmap thresholds (glibc mallopt or MALLOC_TRIM_THRESHOLD_, MALLOC_MMAP_THRESHOLD_); keep and reuse request buffers.",
      "Per process, madvise and munmap calls now and before; the verdict"),
 83: ("83_mem_high", "memcg_throttle.py", "mem_high", "a program is throttled by its memory group's soft limit (memory.high)",
      "Memory (cgroup)", "The memory group's soft limit (memory.high) is below what the program uses; the kernel makes the program's own threads reclaim group memory on each allocation and may make them sleep; nothing is killed.",
      "A containerised program slows down, its memory sits just at a limit, and there are no OOM kills.",
      "`memcg_throttle.py` counts, per process seen in the baseline, memory-group reclaims in its own threads and their time, now and before, and SIGKILLs in the slice.",
      "A hard memory limit (blueprint 4): the same reclaim, but the OOM killer ends processes; this tool stands aside when it sees kills. A hard limit that reclaims WITHOUT killing looks the same: then the trace cannot tell memory.high from memory.max; read the group's memory.high and memory.max.\nPage cache pushed out or swap thrashing inside the group (blueprints 67, 68): the same reclaim appears in the program's threads; those blueprints check who pushes and whether pages go to swap.",
      "mm_vmscan_memcg_reclaim_(begin|end)|signal_generate|sched_switch", "THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT", "NOT A SOFT-LIMIT THROTTLE",
      "Raise memory.high for the group (or remove it) to fit the working set; reduce the program's memory.",
      "Per process, memory-group reclaims in its threads now and before, and kills in the slice; the verdict"),
 84: ("84_slab_growth", "neg_lookups.py", "slab_growth", "a program looks up names that do not exist at a huge rate, filling kernel memory with negative dentries (slab growth)",
      "Memory (kernel slab)", "Each failed name lookup leaves a negative dentry in kernel memory; a program that looks up new non-existent names without end grows the slab charged to its group while its own memory stays flat.",
      "A container's memory grows and it gets near its limit, but the program's own memory is flat; the host's slab (dentry) is large.",
      "`neg_lookups.py` counts, per process seen in the baseline, stat-type and open calls failing with ENOENT (-2), now and before.",
      "A slow memory leak (blueprint 98): the program's own mappings grow.\nA file scan (blueprint 70): existing files are opened, the lookups succeed.",
      "syscall_exit_(newfstatat|statx|newlstat|openat|open|access|faccessat)|sched_switch", "NEGATIVE LOOKUPS FILL KERNEL MEMORY", "NO NEGATIVE-LOOKUP STORM",
      "Stop the program probing non-existent names (cache the answer, use one known path); limit negative dentries (newer kernels) or drop caches as a stopgap.",
      "Per process, failed name lookups now and before; the verdict"),
 85: ("85_flock_contention", "flock_wait.py", "flock_contention", "workers queue for one file lock (flock) whose holder keeps it too long",
      "Locks (file)", "Workers take the same file lock (flock) around each request and the holder does slow work inside it; each flock waits for the holders before it.",
      "Throughput falls and latency rises for workers that share a lock file, while CPU, disk and network are fine.",
      "`flock_wait.py` measures, per process seen in the baseline, flock calls and their mean time, now and before.",
      "A stale lock file (blueprint 78): creates fail with EEXIST, no flock wait.\nA mutex in memory (blueprints 14, 25): the wait is in futex.",
      "syscall_(entry|exit)_flock|sched_switch", "WORKERS QUEUE FOR A FILE LOCK", "NO FILE-LOCK QUEUE",
      "Keep the lock only around the critical part; move slow work out of it; use finer locks.",
      "Per process, flock calls and their mean time now and before; the verdict"),
 86: ("86_slow_log_volume", "sync_write_wait.py", "slow_log_volume", "synchronous writes (a log written with O_SYNC) on a slow volume block the request path",
      "Storage (synchronous writes)", "The program writes synchronously (O_SYNC, or write + fsync) on the request path to a volume that became slow, so every request waits for the device.",
      "Requests slow down; CPU, locks and network are fine; the program writes a log or journal on each request.",
      "`sync_write_wait.py` measures, per process seen in the baseline, write-type calls and their mean time, and its create/remove calls' mean time, now and before.",
      "A slow network file system (blueprint 87): creates and removes slow down too.\nA slow or capped device (blueprints 65, 66): the program's synchronous writes slow down in exactly the same way; those blueprints check the device and the I/O limit, so run them too.\nWriteback throttling (blueprint 74): buffered writes wait at the dirty limit, not synchronous ones.\nA system logger writing under memory pressure also shows slow writes: check that the slow writer is the program on the request path.",
      "syscall_(entry|exit)_(write|pwrite64|writev|fsync|fdatasync|openat|open|creat|unlink|unlinkat|rename|renameat|renameat2|mkdir|mkdirat)|sched_switch",
      "SYNCHRONOUS WRITES WAIT ON A SLOW VOLUME", "NO SLOW SYNCHRONOUS WRITES",
      "Move the log off the request path (buffer it, write it from another thread), drop O_SYNC where it is not needed, or fix the slow volume.",
      "Per process, write calls and namespace calls with their mean time now and before; the verdict"),
 87: ("87_slow_network_fs", "fs_call_wait.py", "slow_network_fs", "file create, open and remove calls wait on a slow network file system",
      "Storage (network file system)", "The program's files are on a network file system (NFS, SMB) whose server or network is slow, so every namespace call waits a round trip.",
      "File-heavy work slows down; creates and removes take tens of ms; the local disk is idle.",
      "`fs_call_wait.py` measures, per process seen in the baseline, its namespace calls (openat, creat, unlink, rename, mkdir) and their mean time, now and before.",
      "Synchronous writes on a slow local volume (blueprint 86): only writes slow down.\nA slow device (blueprint 65): the block layer shows the time.",
      "syscall_(entry|exit)_(openat|open|creat|unlink|unlinkat|rename|renameat|renameat2|mkdir|mkdirat|rmdir)|sched_switch", "FILE CALLS WAIT ON A SLOW FILE SYSTEM", "NO SLOW FILE CALLS",
      "Check the file server and the network to it; keep temporary files on local disk; cache or batch metadata work.",
      "Per process, namespace calls and their mean time now and before; the verdict"),
 88: ("88_timer_slack", "timer_late.py", "timer_slack", "a program's timers fire much later than it asks for (a large timer slack)",
      "CPU and scheduling (timers)", "The thread's timer slack (prctl PR_SET_TIMERSLACK, or a cgroup/systemd setting) is large, so the kernel fires its sleeps and timers up to that much late while the CPU is idle.",
      "A periodic task runs late or irregularly by a fixed amount, with an idle CPU and no lock or I/O wait.",
      "`timer_late.py` measures, per process seen in the baseline, how late its hrtimers fire compared with the time it asked for (p90), now and before.",
      "CPU starvation (blueprint 8): the task is runnable and waits to run, the timer itself fired on time.\nA CPU limit (blueprint 1): the task is throttled after it wakes.",
      "timer_hrtimer_(start|expire_entry)|sched_switch", "TIMERS FIRE LATE (LARGE TIMER SLACK)", "TIMERS ON TIME",
      "Reset the timer slack (prctl PR_SET_TIMERSLACK, the service's TimerSlackNSec) for latency-sensitive tasks.",
      "Per process, timer lateness p90 now and before; the verdict"),
 89: ("89_kernel_hot_path", "netrx_cost.py", "kernel_hot_path", "each received packet costs the kernel many times more (a long firewall rule list on the hot path)",
      "Network (kernel path)", "Received packets go through much more kernel work each (thousands of netfilter rules checked one by one, a costly hook), so network receive work per packet grows for the same traffic.",
      "Network latency and system CPU rise with no change in traffic; firewall or network policy rules were added.",
      "`netrx_cost.py` measures network receive softirq (NET_RX) runs, their total and mean time, now and before.",
      "A packet flood (blueprint 90): many more NET_RX runs, each as cheap as before.\nNetwork delay (blueprint 51): the wait is on the wire, not in kernel CPU.",
      "irq_softirq_(entry|exit)", "EACH RECEIVED PACKET COSTS THE KERNEL MORE", "NO COSTLIER RECEIVE PATH",
      "Shorten the rule list (sets, earlier accept rules, nftables maps); remove costly hooks from the hot path.",
      "NET_RX runs and their mean time now and before; the verdict"),
 90: ("90_softirq_storm", "netrx_flood.py", "softirq_storm", "a flood of received packets keeps one CPU in network receive work (softirq storm)",
      "Network (interrupts)", "A flood of small packets makes the network receive softirq run far more often on one CPU, taking CPU time from the programs there.",
      "A program on one CPU slows down while its own work is unchanged; that CPU shows high softirq time.",
      "`netrx_flood.py` counts network receive softirq (NET_RX) runs and time per CPU, now and before.",
      "A costlier receive path (blueprint 89): the same number of runs, each much longer.\nCPU starvation by another program (blueprint 8): a program, not softirq, takes the CPU.",
      "irq_softirq_(entry|exit)", "A PACKET FLOOD KEEPS ONE CPU IN NETWORK RECEIVE WORK", "NO PACKET FLOOD",
      "Find and stop the flood's source; spread receive work over CPUs (RSS, RPS); move the program off that CPU.",
      "Per CPU, NET_RX runs and time now and before; the verdict"),
 91: ("91_signal_kill", "killed_by.py", "signal_kill", "a program is killed again and again by another process (a fatal signal sent with kill)",
      "Process lifecycle", "Another process (a script, a watchdog, a health check) keeps sending the program a fatal signal, and a supervisor restarts it.",
      "A program keeps restarting; its logs show no crash or error before it ends.",
      "`killed_by.py` counts fatal signals (SIGKILL, SIGTERM, SIGINT, SIGQUIT, SIGHUP) sent by one process to another with a different name, per target, and the target's restarts.",
      "A crash on the program's own fault (blueprint 92): the kernel raises the signal for the process itself.\nThe OOM killer (blueprint 4): the kernel kills, under a memory limit.",
      "signal_generate|sched_process_exec", "A PROGRAM IS KILLED BY ANOTHER PROCESS", "NO PROGRAM KILLED BY ANOTHER PROCESS",
      "Find the sender (its name is in the verdict) and stop it or fix its rule (a health check timeout, a cleanup script).",
      "Per target, fatal signals sent by other processes now and before, the top sender and restarts; the verdict"),
 92: ("92_crash_signal", "crash_sig.py", "crash_signal", "a program crashes again and again on a fatal signal raised by its own fault",
      "Process lifecycle", "The program hits a fault of its own (an invalid memory access, an abort, a bus or arithmetic error); the kernel raises the fatal signal for it and a supervisor restarts it.",
      "A program keeps restarting with a crash (segfault, abort) in its logs or exit status.",
      "`crash_sig.py` counts SIGSEGV, SIGABRT, SIGBUS, SIGFPE and SIGILL raised for a process by itself, per program, and its restarts; a program that others are killing at the same time is left out.",
      "A kill by another process (blueprint 91): another sender, code 0.\nThe OOM killer (blueprint 4): SIGKILL from the kernel under a memory limit.",
      "signal_generate|sched_process_exec", "A PROGRAM CRASHES ON ITS OWN FAULT", "NO CRASH LOOP",
      "Read the crash (core dump, the runtime's crash log) to find the faulting code; roll back the change that brought it.",
      "Per program, crashes now and before and restarts; the verdict"),
 93: ("93_orphan_procs", "busy_orphans.py", "orphan_procs", "busy processes are left running after the job that started them has ended (orphans)",
      "Process lifecycle", "A job starts helper processes and exits without stopping them; they are reparented and keep running, and each such job adds more.",
      "Host CPU use climbs step by step although the workload is the same; many old processes of one kind are running.",
      "`busy_orphans.py` finds processes forked in the slice whose parent exited while they stayed alive and kept using CPU, and the CPU of all processes with their name, now and before.",
      "A fork storm (blueprint 13): processes are created very fast and end quickly.\nZombies (blueprint 48): processes that ended but were not reaped; they use no CPU.",
      "sched_process_(fork|exit)|sched_stat_runtime", "BUSY PROCESSES ARE LEFT BEHIND (ORPHANS)", "NO BUSY ORPHANS",
      "Stop the leftover processes; make the job stop its helpers (a process group, a cgroup, a subreaper that kills them).",
      "Busy orphans in the slice and their name's CPU now and before; the verdict"),
 95: ("95_cache_stampede", "call_bursts.py", "cache_stampede", "a cache emptied all at once sends every request to the backend together (cache stampede)",
      "Dependencies (cache)", "Many cache entries expire or are flushed at the same time, so all requests miss together and hit the backend in a burst, again and again.",
      "A backend sees periodic load spikes and its latency rises inside them, while the front traffic is steady.",
      "`call_bursts.py` counts, per application process seen in the baseline (host services such as the DNS resolver and the container runtime are not counted), backend calls (connect, sendto, and write to a descriptor above 2) per second, the bursts among them and the baseline's busiest second.",
      "A retry storm (blueprint 61): calls repeat after failures, with errors.\nConnection churn (blueprint 45): steady extra connects, not bursts.",
      "syscall_entry_(connect|sendto|write)|sched_switch", "BACKEND CALLS COME IN STAMPEDES", "NO CALL BURSTS",
      "Spread cache expiry (jitter), refresh entries before they expire, let one request refill a key (request coalescing).",
      "Per application process (host services not counted), backend calls per second, bursts and the baseline peak; the verdict"),
 96: ("96_poison_message", "repeat_error.py", "poison_message", "a consumer is stuck on one bad message, failing and retrying it without end (poison message)",
      "Dependencies (queue)", "One queue item always fails; it is put back at the head and taken again at once, so the consumer repeats the same failure and the queue behind it waits.",
      "A queue stops draining; the consumer is busy and logs the same error again and again.",
      "`repeat_error.py` counts, per thread of a process seen in the baseline, message writes (16 bytes or more) now and the process's before, and the share of the same size (the same line).",
      "A slow consumer (blueprint 64): the consumer works slowly but on new items, no repeated line.\nA retry storm (blueprint 61): retries go to a remote service.",
      "syscall_entry_write|sched_switch", "A CONSUMER REPEATS THE SAME FAILURE", "NO REPEATED FAILURE",
      "Move the failing item to a dead-letter queue after a few tries; fix the input or the bug it hits.",
      "Per thread, message writes (16+ bytes) now and before and the share of the same size; the verdict"),
 97: ("97_audit_overhead", "audit_load.py", "audit_overhead", "an audit rule logs a large share of all system calls (audit overhead)",
      "Observability side effects", "A broad audit rule (all calls of a user, every file access) makes the kernel build a record for each match; kauditd and auditd become some of the busiest threads and every matched call costs more.",
      "The host's system CPU rises and many programs get a little slower; audit logs grow fast.",
      "`audit_load.py` counts events and CPU time of the audit threads (kauditd, auditd), now and before.",
      "A tracer attached with ptrace (blueprint 81): one program is stopped at each call by a tracer process.\nA CPU limit or noisy neighbour (blueprints 1, 2): CPU is taken, not added to each call.",
      "sched_switch|sched_stat_runtime|syscall_entry_(read|recvfrom|write)", "THE AUDIT SYSTEM LOGS A LARGE SHARE OF ALL CALLS", "NO AUDIT LOAD",
      "Narrow the audit rule (auditctl -l, remove '-S all' or wide rules); exclude busy users or paths.",
      "Events and CPU of kauditd and auditd now and before; the verdict"),
 98: ("98_slow_memory_leak", "mem_growth.py", "slow_memory_leak", "a long-running process keeps taking memory from the kernel and never gives it back (slow memory leak)",
      "Memory (leak)", "The program takes a little more memory every second (mmap, brk) and returns none of it, while its work does not change.",
      "A process's memory grows steadily over minutes or hours until it hits a limit, with no change in load.",
      "`mem_growth.py` sums, per process seen in the baseline, anonymous memory mapped minus memory unmapped plus heap growth, now and before, whether it grows steadily across the slice at a slow rate, and whether its work (scheduling activity) stayed the same.",
      "Negative dentries (blueprint 84): kernel memory grows, the program's own does not.\nAn unbounded cache (blueprint 24): also growth; its blueprint tells a cache from a leak.\nRequests piling up in memory during a slowdown: the program grows while its work falls; this tool asks for the work unchanged. A consumer whose queue backs up while it keeps working looks the same: check whether a queue is growing.",
      "syscall_(entry|exit)_(mmap|munmap|brk)|sched_switch", "A PROCESS KEEPS TAKING MEMORY AND NEVER RETURNS IT", "NO STEADY MEMORY GROWTH",
      "Find the allocation that is never freed (heap profiler on the running process); restart as a stopgap.",
      "Per process, net anonymous memory growth now and before, its steadiness and the process's work now and before; the verdict"),
 99: ("99_short_timeout", "wait_timeouts.py", "short_timeout", "a client's timeout is shorter than the time the service needs to answer",
      "Dependencies (timeouts)", "The client's request timeout is shorter than the service's normal answer time, so its waits end by timeout and the work is dropped although the service is healthy.",
      "A client reports timeouts against a service that is healthy and answers within its normal time.",
      "`wait_timeouts.py` counts, per thread of a process seen in the baseline, poll/select waits with a short timeout that ended by timeout, at which timeout value, now and before.",
      "A dependency outage (blueprint 15): the service does not answer at all.\nNetwork delay (blueprint 51): answers are late because the network is slow.",
      "syscall_(entry|exit)_(poll|ppoll|select|pselect6)|sched_switch", "A CLIENT'S WAITS END BY TIMEOUT", "NO TIMEOUT STORM",
      "Set the client's timeout above the service's normal answer time (its p99 plus a margin); add a retry with backoff only for real failures.",
      "Per thread, waits that ended by a short timeout now and before; the verdict"),
 94: ("94_stuck_call", "stuck_calls.py", "stuck_call", "a program's threads are stuck in a call that never returns (waiting on a local object no one will serve)",
      "Process lifecycle (blocked calls)", "Worker threads entered a call that waits for another party (opening a FIFO with no writer, waiting for a child that never exits, reading a pipe no one closes); that party never comes, so the calls never return and the workers stop.",
      "A program stops serving although it is alive, uses no CPU and its locks are free.",
      "`stuck_calls.py` finds, in one long slice, threads whose last event is a call's entry with no exit for 10 s or more, per process and call, whether the process was working before, and whether its work then stopped (a process that goes on working is waiting on purpose).",
      "A deadlock (blueprint 14): the threads wait in futex on locks.\nA dependency outage (blueprint 15): the threads wait for a remote peer (recvfrom).",
      "syscall_(entry|exit)_", "THREADS ARE STUCK IN A CALL THAT NEVER RETURNS", "NO STUCK CALLS",
      "Find the other party the call waits for (the FIFO's writer, the child) and fix it; give such calls a timeout (non-blocking open, waitpid with WNOHANG, poll with a timeout).",
      "In one long slice, threads hung in a non-idle call, whether their process was working before and stopped after; the verdict"),
}
CLASS = {}


def calib(tool):
    """own found by language, healthy fired, reversed fired, other fired, missed lines; from <tool>.tsv"""
    p = os.path.join(CALIB, tool.replace(".py", ".tsv"))
    rows = list(csv.reader(open(p), delimiter="\t"))
    return rows


def numbers(bp):
    folder, tool, prob, *_ , yes, no, fix, does = BP[bp]
    rows = [r for (b, _), r in SWEEP.items() if b == str(bp)]
    own = [r for r in rows if r["problem"] == prob and r["mode"] == "fault"]
    found = Counter(); total = Counter()
    for r in own:
        lang = r["run_id"].split("__")[1].split("-")[1]
        total[lang] += 1; found[lang] += r["fired"] == "1"
    healthy = [r for r in rows if r["problem"] == prob and r["mode"] != "fault"]
    other = [r for r in rows if r["problem"] != prob]
    fired_other = [r for r in other if r["fired"] == "1"]
    fire = re.compile("^" + re.escape(yes))
    rev = [r for r in calib(tool) if r[1] == prob and r[3] == "reversed"]
    return (found, total, sum(r["fired"] == "1" for r in healthy), len(healthy),
            sum(bool(fire.search(r[4])) for r in rev), len(rev), len(fired_other), len(other), own, healthy, fired_other)


def write(bp, note):
    folder, tool, prob, title, pclass, confirms, when, background, looks, ev, yes, no, fix, does = BP[bp]
    found, total, hf, hn, rf, rn, of, on, own, healthy, fired_other = numbers(bp)
    nf, nt = sum(found.values()), sum(total.values())
    langs = ", ".join(f"{l} {found[l]}/{total[l]}" for l in sorted(total))
    long = bp == 94
    by_prob = Counter(r["problem"] or "normal" for r in fired_other)
    probs = "; ".join(f"{p} {n}" for p, n in by_prob.most_common())
    status = (f"Calibrated on its own v4 runs ({nf} of {nt} found: {langs}; healthy twins {hf} of {hn} fired) and swept on all "
              f"{on + nt + hn} runs ({of} other runs fired" + (f": {probs}" if of else "") + "). " + (note or "") +
              "Not run by an agent yet.")
    measure_sugg = ([f"extract_slice.sh $TRACE <day> <fault_time> 60 $WORK/s.txt $EV", f"{tool} $WORK/s.txt 60"] if long else
                    [f"extract_slice.sh $TRACE <day> <base_time> 20 $WORK/b.txt $EV",
                     f"extract_slice.sh $TRACE <day> <fault_time> 20 $WORK/f.txt $EV", f"{tool} $WORK/b.txt $WORK/f.txt 20"])
    orient_read = ("The last table is the trace data written per 10 s. Take ONE 60 s slice that starts about 20 s BEFORE the "
                   "program stopped working (or before the suspect time), so the calls that never return start inside it; the "
                   "baseline time is not used, set it to the same value." if long else
                   "The last table is the trace data written per 10 s. If you were given a suspect time, take a slice that starts "
                   "30 s after it. The baseline slice is the same length, 40 s before the suspect time, with the same traffic. Both "
                   "must lie inside the trace.")
    usage = f"{tool} <long_slice> <secs>" if long else f"{tool} <baseline_slice> <fault_slice> <secs>"
    y = {
        "id": prob, "fault_type": prob, "title": title, "problem_class": pclass, "confirms": confirms,
        "evidence": "An LTTng kernel trace only", "not_used": "Logs, metrics, spans, source code", "when_to_use": when,
        "status": status, "background": background + "\n", "lookalikes": looks + "\n",
        "tools": {"idx_summary.py": {"does": "Date, span, health", "usage": "idx_summary.py <trace_dir> [--rate SECONDS]"},
                  "extract_slice.sh": {"does": "Cuts one slice with the events you name",
                                       "usage": "extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'"},
                  tool: {"does": does, "usage": usage}},
        "vars": {"EV": ev},
        "facts": {"day": "trace date, YYYY-MM-DD (UTC)", "trace_start": "first packet time, HH:MM:SS",
                  "trace_end": "last packet time, HH:MM:SS", "fault_time": "start of the suspect slice, HH:MM:SS",
                  "base_time": "start of the baseline slice, HH:MM:SS"},
        "start": "check_trace",
        "steps": {
            "check_trace": {"kind": "fixed", "goal": "Know the date, when the trace starts and ends, and whether it is healthy.",
                            "run": [["idx_summary.py", "$TRACE"]],
                            "extract": {"day": r"^date \(UTC\)\s*:\s*(\S+)", "trace_start": r"^trace start\s*:\s*(\d\d:\d\d:\d\d)",
                                        "trace_end": r"^trace end\s*:\s*(\d\d:\d\d:\d\d)", "duration_s": r"^duration\s*:\s*([\d.]+)",
                                        "lost_events": r"^lost events\s*:\s*(.+)$"},
                            "next": "orient"},
            "orient": {"kind": "guided", "goal": "Pick a suspect time" + ("" if long else " and a baseline time, 20 s each") + ".",
                       "suggested": ["idx_summary.py $TRACE --rate 10"], "read": orient_read + "\n",
                       "sets": ["fault_time", "base_time"], "budget": 3,
                       "outcomes": {"times_chosen": {"when": "both times are chosen", "next": "measure"}}},
            "measure": {"kind": "guided", "goal": "Run the tool on the slice" + ("" if long else "s") + ".",
                        "suggested": measure_sugg,
                        "read": "One table and one VERDICT line." + ("" if long else " A process that only appeared in the suspect slice is not counted.") + "\n",
                        "sets": [], "budget": 5,
                        "outcomes": {"yes": {"when": f"the tool reads {yes}", "line": f"VERDICT: {yes}", "verdict": "confirmed",
                                             "fault_type": prob, "next": "report"},
                                     "no": {"when": f"the tool reads {no}", "line": f"VERDICT: {no}",
                                            "stop": "No sign of this fault in the slice" + ("" if long else "s") + ". Not this fault."}}},
        },
        "report": f"fault_type: {prob}. Copy the VERDICT line. Fix: {fix}\n",
        "measured": ["Per-run lines: `RESULTS.md` next to this file.",
                     f"**Own runs: {nf} of {nt}** ({langs}); healthy twins {hf} of {hn} fired" + ("" if long else f"; reversed {rf} of {rn} fired"
                     + (" (before the post-sweep change)" if bp in CHANGED else "")) + ".",
                     f"**On all {on + nt + hn} runs:** {of} of the {on} other runs fired" + (f" ({probs}); each is named in RESULTS.md and the look-alikes above" if of else "") + ".",
                     "The bars and every later change are in the tool's header, with the reason."],
    }
    head = f"# Blueprint {bp} as a structure (13-12-2026, T0.5). The source of BLUEPRINT.md (bp_render.py) and of the agent's steps.\n\n"
    path = f"Blueprint/latency/{folder}/blueprint.yaml"
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(head + yaml.safe_dump(y, sort_keys=False, allow_unicode=True, width=120))
    # RESULTS.md: every own and healthy run's verdict line
    res = [f"# Blueprint {bp} results (tool only, 13-12-2026; sweep 14-12-2026)\n",
           f"Tested on Trillium on its own v4 runs (controlled tier: small programs; 3 fault runs and 1 healthy twin per language), "
           f"then swept on every run of the dataset ({on + nt + hn}: v2, v3 and v4, the healthy twins and the normal runs). " +
           ("One 60 s slice from 20 s before the injection. " if long else "Slices: 20 s from 40 s before the injection (baseline) and from 30 s after it (suspect). ") +
           "Tool only, no agent yet. Every change to the tool after a test is in its header, with the reason.\n",
           f"**Own fault runs found: {nf} of {nt}** ({langs}). **Healthy twins fired: {hf} of {hn}.** " +
           ("" if long else f"Reversed (the suspect slice as the baseline, calibration{', before the post-sweep change' if bp in CHANGED else ''}): {rf} of {rn} fired. ") +
           f"**Other runs that fired: {of} of {on}**" + (f" ({probs})" if of else "") + ".\n",
           (note + "\n") if note else "",
           f"| run | `{tool}` |", "|---|---|"]
    for r in sorted(own + healthy, key=lambda r: (r["mode"] != "fault", r["run_id"])):
        short = "__".join(r["run_id"].split("__")[1:]).replace("controlled-", "").replace("__default", "")
        res.append(f"| {short} | {r['verdict'].replace('|', '/')} |")
    if fired_other:
        res += ["", f"Other runs that fired in the sweep ({of}); each is a look-alike in the blueprint or a reason in the tool's header:", "",
                "| run | problem | verdict |", "|---|---|---|"]
        for r in sorted(fired_other, key=lambda r: (r["problem"], r["run_id"])):
            res.append(f"| {r['run_id']} | {r['problem'] or 'normal'} | {r['verdict'].replace('|', '/')[:240]} |")
    open(f"Blueprint/latency/{folder}/RESULTS.md", "w", encoding="utf-8", newline="\n").write("\n".join(res) + "\n")
    subprocess.run([sys.executable, "Blueprint/agent/bp_render.py", path], check=False)
    return nf, nt


NOTES = {
    78: "Node misses all 3: Ubuntu's libuv sends Node's file operations through io_uring and the kernel profile has no io_uring events, so the failing creates are not in the trace (a data limit, not a bar). ",
    97: "C fault run 3 has a corrupt record 7 s after the injection (no event record class with ID 65533): reading its trace from the start stops there, so the calibration saw an empty suspect slice; the sweep cut its slices through the trace index, which skips that packet, and found it. Cut this run through the index (extract_slice.sh does). ",
    99: "Go and Node keep request deadlines in event-loop timers, so their waits end by timeout fault or not; this tool cannot see them (a measured limit). Calibrated on slices cut without sched_switch; the other system calls in them named the processes. ",
    94: "Node's child setting is missed (3 runs): its wait for the child shows only as futex waits in the libuv pool, which count as idle (a measured limit). ",
    95: "Go fault run 3 is missed: its steady socket writes (median 135 a second) make its bursts only x2.8 the median; not tuned further, a looser bar would fit this one run. ",
}
if __name__ == "__main__":
    only = [int(x) for x in os.environ.get("ONLY", "").split(",") if x]
    for bp in sorted(BP):
        if only and bp not in only:
            continue
        if not os.path.exists(os.path.join(CALIB, BP[bp][1].replace(".py", ".tsv"))):
            print(f"{bp}: no calibration table yet"); continue
        nf, nt = write(bp, NOTES.get(bp, ""))
        print(f"{bp} {BP[bp][2]}: {nf}/{nt}")
