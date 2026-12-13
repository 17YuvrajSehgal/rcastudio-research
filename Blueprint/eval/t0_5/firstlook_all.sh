#!/bin/bash
# firstlook_all.sh - run on Trillium. METHOD.md Step 2 for the new problems of T0.5: one C fault run per problem
# (r1; for stuck_call both settings), baseline 20 s from injection-40 s, fault 20 s from injection+30 s (as for
# blueprints 57-74), every event, counted by firstlook.py. Output: $OUT/<problem>_<setting>.txt. Resumable.
#   bash firstlook_all.sh            JOBS=6 by default (login node, nice)
set -uo pipefail
S=/scratch/yuvraj17/stratatrace; REPO=$S/repo; OUT=${OUT:-$S/results/t0_5/firstlook}; JOBS=${JOBS:-6}
export BT2=$S/tools/bt21.sh OUT REPO; mkdir -p $OUT
python3 - "$REPO/dataset/catalog/runs.csv" "$S/dataset" > $OUT/runs.tsv <<'PY'
import csv, sys, os
for r in csv.DictReader(open(sys.argv[1])):
    if r["campaign"] in ("v4-batch5", "v4-t08") and r["language"] == "c" and r["mode"] == "fault" and r["repeat"] == "1":
        print(f"{r['problem']}_{r['setting']}", os.path.join(sys.argv[2], r["path"]), r["injection_start_utc"], r["target"], sep="\t")
PY
one() {
  local key=$1 R=$2 inj=$3 tgt=$4 O=$OUT/$1.txt
  [ -s $O ] && return 0
  local CTF; CTF=$(dirname $(find $R/kernel -name metadata | head -1))
  w() { nice -n 19 $BT2 --clock-gmt --begin "$(date -u -d "$inj $1 seconds" '+%Y-%m-%d %H:%M:%S')" \
        --end "$(date -u -d "$inj $(($1 + 20)) seconds" '+%Y-%m-%d %H:%M:%S')" "$CTF" 2> /dev/null; }
  { w -40; echo "=== FAULT"; w 30; } | python3 $REPO/Blueprint/eval/t0_5/firstlook.py "$tgt" > $O.part && mv $O.part $O
  echo "done $key"
}
export -f one
echo "runs: $(wc -l < $OUT/runs.tsv), start $(date -u +%H:%M)"
xargs -a $OUT/runs.tsv -P $JOBS -L 1 bash -c 'one "$0" "$1" "$2" "$3"'
echo "FIRSTLOOK DONE $(date -u +%H:%M): $(ls $OUT/*.txt | grep -vc runs.tsv) files"
