#!/bin/bash
# sweep_t05.sh - false-alarm sweep for the tools of blueprints 75-99 (T0.5) on EVERY run of the dataset (1498: v2,
# v3, v4 incl. healthy twins and v2 normal runs), found through dataset/catalog/runs.csv. Run on the Trillium login
# node (nice). A tool's own problem is scored by its RESULTS.md (the calibration); every other run is a false-alarm test.
# Per run: two 20 s slices (baseline from injection-40 s, suspect from injection+30 s; a run with no injection time
# uses trace start + 100 s) with the union of the tools' events, and one 60 s slice from injection-20 s with every
# system call (tool 94). Each tool reads its OWN event list, filtered from the union slice (as extract_slice.sh would
# cut it), then the slices are deleted. Tool only, no LLM. Resumable: a run whose .done marker exists is skipped.
#   bash sweep_t05.sh                       JOBS=8
#   PILOT=<run_id> bash sweep_t05.sh        one run, timed
#   ONLY_BP="94 95" W=<dir> bash sweep_t05.sh   only these tools (a re-sweep after a change), into another folder
set -uo pipefail
S=/scratch/yuvraj17/stratatrace; REPO=$S/repo; L=$REPO/Blueprint/latency
W=${W:-$S/work/sweep_t05}; JOBS=${JOBS:-8}
export BT2=$S/tools/bt21.sh TMPDIR=$W/tmp; mkdir -p $W/out $W/tmp
X=$L/74_writeback_throttle/tools/extract_slice.sh
SC='semget|semctl|inotify_add_watch|inotify_rm_watch|read|pread64|readv|openat|open|creat|mkdir|mkdirat|accept|accept4|ptrace|madvise|munmap|brk|mmap|newfstatat|statx|newlstat|access|faccessat|flock|write|pwrite64|writev|fsync|fdatasync|unlink|unlinkat|rename|renameat|renameat2|rmdir|connect|sendto|poll|ppoll|select|pselect6'
EV="syscall_(entry|exit)_($SC)\b|udp_fail_queue_rcv_skb|mm_vmscan_memcg_reclaim_(begin|end)|signal_generate|timer_hrtimer_(start|expire_entry)|irq_softirq_(entry|exit)|sched_process_(fork|exit|exec)|sched_stat_runtime|sched_switch"
ELONG='syscall_(entry|exit)_|sched_process_exit'
# blueprint ; tool ; the tool's own event list
TOOLS="75;75_sem_leak/tools/sem_fail.py;syscall_exit_(semget|semctl)|sched_switch
76;76_inotify_limit/tools/watch_fail.py;syscall_exit_(inotify_add_watch|inotify_rm_watch)|sched_switch
77;77_disk_read_errors/tools/read_eio.py;syscall_exit_(read|pread64|readv)|sched_switch
78;78_stale_lock/tools/lock_exists.py;syscall_exit_(openat|open|creat|mkdir|mkdirat)|sched_switch
79;79_accept_herd/tools/accept_herd.py;syscall_exit_(accept|accept4)
80;80_udp_drops/tools/udp_drop.py;udp_fail_queue_rcv_skb
81;81_ptrace_attached/tools/tracer.py;syscall_entry_ptrace|sched_switch
82;82_trim_storm/tools/trim_rate.py;syscall_entry_(madvise|munmap|brk)|sched_switch
83;83_mem_high/tools/memcg_throttle.py;mm_vmscan_memcg_reclaim_(begin|end)|signal_generate|sched_switch
84;84_slab_growth/tools/neg_lookups.py;syscall_exit_(newfstatat|statx|newlstat|openat|open|access|faccessat)|sched_switch
85;85_flock_contention/tools/flock_wait.py;syscall_(entry|exit)_flock|sched_switch
86;86_slow_log_volume/tools/sync_write_wait.py;syscall_(entry|exit)_(write|pwrite64|writev|fsync|fdatasync|openat|open|creat|unlink|unlinkat|rename|renameat|renameat2|mkdir|mkdirat)|sched_switch
87;87_slow_network_fs/tools/fs_call_wait.py;syscall_(entry|exit)_(openat|open|creat|unlink|unlinkat|rename|renameat|renameat2|mkdir|mkdirat|rmdir)|sched_switch
88;88_timer_slack/tools/timer_late.py;timer_hrtimer_(start|expire_entry)|sched_switch
89;89_kernel_hot_path/tools/netrx_cost.py;irq_softirq_(entry|exit)
90;90_softirq_storm/tools/netrx_flood.py;irq_softirq_(entry|exit)
91;91_signal_kill/tools/killed_by.py;signal_generate|sched_process_exec
92;92_crash_signal/tools/crash_sig.py;signal_generate|sched_process_exec
93;93_orphan_procs/tools/busy_orphans.py;sched_process_(fork|exit)|sched_stat_runtime
95;95_cache_stampede/tools/call_bursts.py;syscall_entry_(connect|sendto|write)|sched_switch
96;96_poison_message/tools/repeat_error.py;syscall_entry_write|sched_switch
97;97_audit_overhead/tools/audit_load.py;sched_switch|sched_stat_runtime|syscall_entry_(read|recvfrom|write)
98;98_slow_memory_leak/tools/mem_growth.py;syscall_(entry|exit)_(mmap|munmap|brk)|sched_switch
99;99_short_timeout/tools/wait_timeouts.py;syscall_(entry|exit)_(poll|ppoll|select|pselect6)\\b|sched_switch"
full_cut() {   # no index/ (v4 runs): babeltrace over the full trace, trimmed to the window
  local ts=$1 len=$2 out=$3 ev=$4 end; end=$(date -u -d "$ts UTC + $len seconds" "+%Y-%m-%d %H:%M:%S")
  nice -n 19 $BT2 --clock-gmt --begin "$ts" --end "$end" "$CTF" 2>/dev/null | { grep -E "$ev" || true; } > $out
}
one() {
  local id=$1 R=$2 A=$3
  local O=$W/out/$id; [ -f $O/.done ] && return
  # A lock per run (mkdir is atomic on the shared file system): two sweeps (login node + a SLURM job) never work
  # on the same run. A lock older than STALE_MIN minutes without .done was left by a killed sweep (time limit):
  # it is taken over, so a stopped job loses only its unfinished runs and the next submission redoes them.
  local K=$W/lock/$id
  if ! mkdir $K 2> /dev/null; then
    [ -n "$(find $K -maxdepth 0 -mmin +${STALE_MIN:-45} 2> /dev/null)" ] || return 0
    rm -rf $K; mkdir $K 2> /dev/null || return 0
  fi
  [ -f $O/.done ] && { rmdir $K; return; }
  rm -rf $O; mkdir -p $O
  local CTF; CTF=$(dirname $(find $R/kernel -name metadata 2>/dev/null | head -1))
  [ -d "$CTF" ] || { echo "NO KERNEL TRACE" > $O/FAILED; touch $O/.done; return; }
  if [ -z "$A" ]; then
    local o; o=$(python3 $L/74_writeback_throttle/tools/idx_summary.py "$CTF")
    A="$(echo "$o" | awk '/^date \(UTC\)/{print $4}')T$(echo "$o" | awk '/^trace start/{print substr($4,1,8)}')Z"
    A=$(date -u -d "$A + 100 seconds" +%Y-%m-%dT%H:%M:%SZ)
  fi
  local T=$W/tmp/$id; mkdir -p $T
  at() { local n=$1; if [ "${n#-}" != "$n" ]; then date -u -d "$A - ${n#-} seconds" "+%Y-%m-%d %H:%M:%S"; else date -u -d "$A + ${n#+} seconds" "+%Y-%m-%d %H:%M:%S"; fi; }
  nice -n 19 bash $X "$CTF" $(at -40) 20 $T/b "$EV" >> $T/x.log 2>&1
  nice -n 19 bash $X "$CTF" $(at +30) 20 $T/f "$EV" >> $T/x.log 2>&1
  want94=1; [ -n "${ONLY_BP:-}" ] && { [[ " $ONLY_BP " == *" 94 "* ]] || want94=; }
  [ -n "$want94" ] && nice -n 19 bash $X "$CTF" $(at -20) 60 $T/l "$ELONG" >> $T/x.log 2>&1
  [ -s $T/b ] || full_cut "$(at -40)" 20 $T/b "$EV"
  [ -s $T/f ] || full_cut "$(at +30)" 20 $T/f "$EV"
  [ -z "$want94" ] || [ -s $T/l ] || full_cut "$(at -20)" 60 $T/l "$ELONG"
  for s in b f; do [ -s $T/$s ] || { echo "SLICE FAILED $s ($(tail -1 $T/x.log))" > $O/FAILED; rm -rf $T; touch $O/.done; return; }; done
  while IFS=';' read -r bp tool ev; do
    [ -n "${ONLY_BP:-}" ] && [[ " $ONLY_BP " != *" $bp "* ]] && continue
    grep -E "$ev" $T/b > $T/tb; grep -E "$ev" $T/f > $T/tf
    nice -n 19 python3 $L/$tool $T/tb $T/tf 20 > $O/$bp.out 2>&1
  done <<< "$TOOLS"
  [ -n "$want94" ] && nice -n 19 python3 $L/94_stuck_call/tools/stuck_calls.py $T/l 60 > $O/94.out 2>&1
  echo "$A" > $O/injection_utc; rm -rf $T; touch $O/.done; rmdir $K 2> /dev/null
}
export -f one full_cut; export W L X EV ELONG TOOLS BT2 STALE_MIN ONLY_BP
python3 - "$REPO/dataset/catalog/runs.csv" "$S/dataset" > $W/runs.tsv <<'PY'
import csv, sys, os
for r in csv.DictReader(open(sys.argv[1])):
    print(r["run_id"], os.path.join(sys.argv[2], r["path"]), r["injection_start_utc"] if r["mode"] != "normal" else "", sep="\t")
PY
if [ -n "${PILOT:-}" ]; then grep -P "^$PILOT\t" $W/runs.tsv | while IFS=$'\t' read -r id R A; do time one "$id" "$R" "$A"; done; exit; fi
mkdir -p $W/lock
# REVERSE=1 (the SLURM job): take the list from the end, so a second sweep running from the start meets it in the middle
LIST=$W/runs.tsv; [ -n "${REVERSE:-}" ] && { tac $W/runs.tsv > $W/runs_rev.tsv; LIST=$W/runs_rev.tsv; }
echo "runs: $(wc -l < $LIST), done before: $(ls $W/out/*/.done 2> /dev/null | wc -l), $JOBS at once, reverse=${REVERSE:-0}, start $(date -u +%H:%M)"
xargs -a $LIST -P $JOBS -d '\n' -I{} bash -c 'IFS=$'"'"'\t'"'"' read -r id R A <<< "{}"; one "$id" "$R" "$A"'
echo "SWEEP DONE $(date -u +%H:%M): $(ls $W/out/*/.done | wc -l) of $(wc -l < $W/runs.tsv); failed slices: $(ls $W/out/*/FAILED 2>/dev/null | wc -l)"
