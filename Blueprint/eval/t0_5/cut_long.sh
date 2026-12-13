#!/bin/bash
# cut_long.sh - run on Trillium (login node, nice). T0.5: cut ONE long slice per run, for the tools that need a long
# window (a call that started and never ended, slow growth over minutes). Like cut_slices.sh, but the window, the
# events, the run filter and the output folder are arguments.
#   NAME=stuck OFF=-20 LEN=60 EV='syscall_(entry|exit)_' ONLY='^stuck_call' bash cut_long.sh
#     NAME  output folder $S/work/t05_long_<NAME>/<run_id>/slice.txt
#     OFF   window start relative to the injection, in seconds (negative = before)
#     LEN   window length in seconds
#     EV    grep -E pattern of the events to keep
#     ONLY  grep -E pattern on the run id (default: all 419 new runs)
set -uo pipefail
S=/scratch/yuvraj17/stratatrace; REPO=$S/repo; JOBS=${JOBS:-8}
export BT2=$S/tools/bt21.sh W=$S/work/t05_long_$NAME OFF LEN EV; mkdir -p $W
cut1() {
  local id=$1 R=$2 inj=$3 O=$W/$1
  [ -f $O/.done ] && return 0
  rm -rf $O; mkdir -p $O
  local CTF; CTF=$(dirname $(find $R/kernel -name metadata | head -1))
  local b e
  b=$(date -u -d "$inj $OFF seconds" "+%Y-%m-%d %H:%M:%S"); e=$(date -u -d "$inj $((OFF + LEN)) seconds" "+%Y-%m-%d %H:%M:%S")
  nice -n 19 $BT2 --clock-gmt --begin "$b" --end "$e" "$CTF" 2>/dev/null | { grep -E "$EV" || true; } > $O/slice.txt
  echo "$inj" > $O/injection_utc; touch $O/.done; echo "done $id $(wc -l < $O/slice.txt)"
}
export -f cut1
python3 - "$REPO/dataset/catalog/runs.csv" "$S/dataset" "${ONLY:-.}" > $W/runs.tsv <<'PY'
import csv, sys, os, re
for r in csv.DictReader(open(sys.argv[1])):
    if r["campaign"] in ("v4-batch5", "v4-t08") and re.search(sys.argv[3], r["run_id"]):
        print(r["run_id"], os.path.join(sys.argv[2], r["path"]), r["injection_start_utc"], sep="\t")
PY
echo "runs: $(wc -l < $W/runs.tsv), window $OFF..$((OFF + LEN)) s, $JOBS at once, start $(date -u +%H:%M)"
xargs -a $W/runs.tsv -P $JOBS -L 1 bash -c 'cut1 "$0" "$1" "$2"'
echo "LONG CUT DONE $(date -u +%H:%M): $(ls $W/*/.done | wc -l) of $(wc -l < $W/runs.tsv); $(du -sh $W | cut -f1)"
