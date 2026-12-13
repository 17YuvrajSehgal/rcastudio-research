#!/bin/bash
# cut_slices.sh - run on Trillium (login node, nice). T0.5: cut the two calibration slices of every run of the new
# problems (campaigns v4-batch5 and v4-t08) ONCE, with every event the new tools read, so each tool is then tested
# in minutes. Same windows as blueprints 57-74:
#   baseline: 20 s from injection-40 s      suspect: 20 s from injection+30 s
# Out: $W/<run_id>/{base,fault}.txt + injection_utc + .done. Resumable.
#   bash cut_slices.sh                 JOBS=8 by default
#   PILOT=<run_id> bash cut_slices.sh  one run, timed
set -uo pipefail
S=/scratch/yuvraj17/stratatrace; REPO=$S/repo; W=${W:-$S/work/t05_slices}; JOBS=${JOBS:-8}
export BT2=$S/tools/bt21.sh W; mkdir -p $W
# Events of the new tools (research-docs/docs/t0_5-firstlook.md): process life and scheduling, signals, the
# system calls the problems change, memory-cgroup and direct reclaim, softirq and hrtimers, UDP drops, block I/O,
# kprobes (kp_*). Left out on purpose (no tool reads them): getpid (4 M a run in slab_growth) and mm_vmscan
# shrink_slab and lru_isolate (4 M a run in oom_kill; the first cut made 3.3 GB per oom_kill run).
SC='semget|semctl|semop|semtimedop|inotify_add_watch|inotify_rm_watch|inotify_init1|read|pread64|readv|write|pwrite64|writev|fsync|fdatasync|openat|open|creat|close|newfstatat|statx|newlstat|accept|accept4|connect|sendto|recvfrom|flock|fcntl|madvise|mmap|munmap|brk|mremap|ptrace|process_vm_readv|wait4|waitid|kill|tgkill|tkill|rt_sigqueueinfo|execve|clone|clone3|fork|vfork|exit|exit_group|clock_nanosleep|nanosleep|epoll_wait|epoll_pwait|futex|unlink|unlinkat|setitimer'
export EV="syscall_(entry|exit)_($SC)\b|sched_(switch|waking|wakeup|wakeup_new|process_(fork|exit|exec|free|wait)|stat_runtime|migrate_task)|signal_(generate|deliver)|mm_vmscan_(memcg_reclaim|direct_reclaim|lru_shrink_inactive|kswapd_wake)|irq_softirq_(entry|exit|raise)|timer_hrtimer_(start|expire_entry|expire_exit)|udp_fail_queue_rcv_skb|skb_kfree|block_(bio_queue|bio_complete|rq_issue|rq_complete)|kp_|net_dev_queue|net_if_rx\b|writeback_balance_dirty_pages"
cut1() {
  local id=$1 R=$2 inj=$3 O=$W/$1
  [ -f $O/.done ] && return 0
  rm -rf $O; mkdir -p $O
  local CTF; CTF=$(dirname $(find $R/kernel -name metadata | head -1))
  for w in base:-40 fault:30; do
    local n=${w%%:*} off=${w##*:} b e
    b=$(date -u -d "$inj $off seconds" "+%Y-%m-%d %H:%M:%S"); e=$(date -u -d "$inj $((off + 20)) seconds" "+%Y-%m-%d %H:%M:%S")
    nice -n 19 $BT2 --clock-gmt --begin "$b" --end "$e" "$CTF" 2>/dev/null | { grep -E "$EV" || true; } > $O/$n.txt
  done
  echo "$inj" > $O/injection_utc; touch $O/.done; echo "done $id $(wc -l < $O/fault.txt)"
}
export -f cut1
python3 - "$REPO/dataset/catalog/runs.csv" "$S/dataset" > $W/runs.tsv <<'PY'
import csv, sys, os
for r in csv.DictReader(open(sys.argv[1])):
    if r["campaign"] in ("v4-batch5", "v4-t08"):
        print(r["run_id"], os.path.join(sys.argv[2], r["path"]), r["injection_start_utc"], sep="\t")
PY
if [ -n "${PILOT:-}" ]; then grep -P "^$PILOT\t" $W/runs.tsv | while IFS=$'\t' read -r id R inj; do time cut1 $id $R $inj; done; exit; fi
echo "runs: $(wc -l < $W/runs.tsv), $JOBS at once, start $(date -u +%H:%M)"
xargs -a $W/runs.tsv -P $JOBS -L 1 bash -c 'cut1 "$0" "$1" "$2"'
echo "CUT DONE $(date -u +%H:%M): $(ls $W/*/.done | wc -l) of $(wc -l < $W/runs.tsv); $(du -sh $W | cut -f1)"
