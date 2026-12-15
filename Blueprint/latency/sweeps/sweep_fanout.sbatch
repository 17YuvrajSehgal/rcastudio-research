#!/bin/bash
#SBATCH --account=def-naser2
#SBATCH --job-name=sweep-fanout
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --time=01:00:00
#SBATCH --output=/scratch/yuvraj17/stratatrace/slurm-logs/sweep-fanout-%j.out
# Re-sweep of call_fanout.py (blueprints 23 and 50) on EVERY run of the dataset after its 14-12-2026 rule change
# (MIN_IN_KEPT). Per run: two 20 s slices of net_dev_queue (baseline from injection-40 s, suspect from injection+30 s;
# a run with no injection uses trace start + 100 s), as in tools1_32_sweep.sbatch and tools33_64_sweep.sbatch, then
#   23: call_fanout.py f b            (verdict line: CALL AMPLIFICATION)
#   50: call_fanout.py --slower-ok f b  (verdict lines: CALL AMPLIFICATION, MORE CALLS PER REQUEST AND SLOWER ANSWERS)
# One whole node, 128 runs at once. Resumable: .done per run, a lock per run (stale after 45 min); submit again to
# continue after a time limit.
set -uo pipefail
module load python/3.11 > /dev/null 2>&1 || true
S=/scratch/yuvraj17/stratatrace; REPO=$S/repo; L=$REPO/Blueprint/latency
W=${W:-$S/work/sweep_fanout}; JOBS=${JOBS:-128}
export BT2=$S/tools/bt21.sh TMPDIR=$W/tmp; mkdir -p $W/out $W/tmp $W/lock
X=$L/23_code_n_plus_one/tools/extract_slice.sh; EV='net_dev_queue'
one() {
  local id=$1 R=$2 A=$3 O=$W/out/$1 K=$W/lock/$1
  [ -f $O/.done ] && return
  if ! mkdir $K 2> /dev/null; then
    [ -n "$(find $K -maxdepth 0 -mmin +45 2> /dev/null)" ] || return 0
    rm -rf $K; mkdir $K 2> /dev/null || return 0
  fi
  rm -rf $O; mkdir -p $O
  local CTF; CTF=$(dirname $(find $R/kernel -name metadata 2> /dev/null | head -1))
  [ -d "$CTF" ] || { echo "NO KERNEL TRACE" > $O/FAILED; touch $O/.done; rmdir $K; return; }
  if [ -z "$A" ]; then
    local o; o=$(python3 $L/23_code_n_plus_one/tools/idx_summary.py "$CTF")
    A="$(echo "$o" | awk '/^date \(UTC\)/{print $4}')T$(echo "$o" | awk '/^trace start/{print substr($4,1,8)}')Z"
    A=$(date -u -d "$A + 100 seconds" +%Y-%m-%dT%H:%M:%SZ)
  fi
  local T=$W/tmp/$id; mkdir -p $T
  for w in b:-40 f:30; do
    local n=${w%%:*} off=${w##*:} ts
    ts=$(date -u -d "$A $off seconds" "+%Y-%m-%d %H:%M:%S")
    bash $X "$CTF" $ts 20 $T/$n "$EV" >> $T/x.log 2>&1
    [ -s $T/$n ] || $BT2 --clock-gmt --begin "$ts" --end "$(date -u -d "$ts UTC + 20 seconds" '+%Y-%m-%d %H:%M:%S')" "$CTF" 2> /dev/null | { grep -E "$EV" || true; } > $T/$n
  done
  python3 $L/23_code_n_plus_one/tools/call_fanout.py $T/f 20 $T/b > $O/23.out 2>&1
  python3 $L/50_code_chatty_calls/tools/call_fanout.py --slower-ok $T/f 20 $T/b > $O/50.out 2>&1
  rm -rf $T; touch $O/.done; rmdir $K 2> /dev/null
}
export -f one; export W L X EV BT2
python3 - "$REPO/dataset/catalog/runs.csv" "$S/dataset" > $W/runs.tsv <<'PY'
import csv, sys, os
for r in csv.DictReader(open(sys.argv[1])):
    print(r["run_id"], os.path.join(sys.argv[2], r["path"]), r["injection_start_utc"] if r["mode"] != "normal" else "", sep="\t")
PY
if [ -n "${PILOT:-}" ]; then grep -P "^$PILOT\t" $W/runs.tsv | while IFS=$'\t' read -r id R A; do time one "$id" "$R" "$A"; done; exit; fi
echo "runs: $(wc -l < $W/runs.tsv), done before: $(ls $W/out/*/.done 2> /dev/null | wc -l), $JOBS at once, start $(date -u +%H:%M)"
xargs -a $W/runs.tsv -P $JOBS -d '\n' -I{} bash -c 'IFS=$'"'"'\t'"'"' read -r id R A <<< "{}"; one "$id" "$R" "$A"'
echo "SWEEP DONE $(date -u +%H:%M): $(ls $W/out/*/.done | wc -l) of $(wc -l < $W/runs.tsv); failed: $(ls $W/out/*/FAILED 2> /dev/null | wc -l)"
