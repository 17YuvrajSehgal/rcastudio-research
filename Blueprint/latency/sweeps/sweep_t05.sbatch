#!/bin/bash
#SBATCH --account=def-naser2
#SBATCH --job-name=sweep-t05
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --time=01:00:00
#SBATCH --output=/scratch/yuvraj17/stratatrace/slurm-logs/sweep-t05-%j.out
# T0.5 false-alarm sweep (tools 75-99 over all runs) on one whole Trillium CPU node (192 cores): sweep_t05.sh with
# 128 runs at once, taking the run list from the END (a login-node sweep may run from the start; per-run locks keep
# them apart). Resumable: every finished run has a .done marker and is skipped; a run cut short by the time limit
# leaves a stale lock that the next sweep takes over after 45 min. If the hour ends before the list does, submit
# this again: it continues where it stopped.
#   sizing: the busiest v3/v2 app run takes about 10 min single-threaded (babeltrace + grep + 26 tools), a v4 run
#   about 40 s; each uses at most about 1.5 cores and a few GB of memory, so 128 at once fits one 192-core node.
set -uo pipefail
module load python/3.11 > /dev/null 2>&1 || true
cd /scratch/yuvraj17/stratatrace/repo
JOBS=${JOBS:-128} REVERSE=${REVERSE-1} STALE_MIN=45 bash Blueprint/latency/sweeps/sweep_t05.sh
echo "node $(hostname), job done $(date -u +%H:%M); swept $(ls ${W:-/scratch/yuvraj17/stratatrace/work/sweep_t05}/out/*/.done | wc -l) of 1498"
