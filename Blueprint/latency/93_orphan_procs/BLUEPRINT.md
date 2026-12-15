<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: busy processes are left running after the job that started them has ended (orphans)

| | |
|---|---|
| Problem class | Process lifecycle |
| Root cause this blueprint confirms or rejects | A job starts helper processes and exits without stopping them; they are reparented and keep running, and each such job adds more. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** Host CPU use climbs step by step although the workload is the same; many old processes of one kind are running.

**Status.** Calibrated on its own v4 runs (15 of 15 found: c 3/3, go 3/3, java 3/3, node 3/3, python 3/3; healthy twins 0 of 5 fired) and swept on all 1498 runs (0 other runs fired). Not run by an agent yet.

## Part 1. Background

`busy_orphans.py` finds processes forked in the slice whose parent exited while they stayed alive and kept using CPU, and the CPU of all processes with their name, now and before.

Problems that look similar:

- A fork storm (blueprint 13): processes are created very fast and end quickly.
- Zombies (blueprint 48): processes that ended but were not reaped; they use no CPU.

## Part 2. What you need

| Script | What it does | Usage |
|---|---|---|
| `idx_summary.py` | Date, span, health | `idx_summary.py <trace_dir> [--rate SECONDS]` |
| `extract_slice.sh` | Cuts one slice with the events you name | `extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'` |
| `busy_orphans.py` | Busy orphans in the slice and their name's CPU now and before; the verdict | `busy_orphans.py <baseline_slice> <fault_slice> <secs>` |

`EV='sched_process_(fork|exit)|sched_stat_runtime'`

## Part 3. Procedure

The commands are suggestions that worked on the labelled runs. Change them when the trace needs it.

### Step 1. Know the date, when the trace starts and ends, and whether it is healthy. (`check_trace`)

```
idx_summary.py $TRACE
```

Read from the output: `day`, `trace_start`, `trace_end`, `duration_s`, `lost_events`. Next: `orient`.

### Step 2. Pick a suspect time and a baseline time, 20 s each. (`orient`)

```
idx_summary.py $TRACE --rate 10
```

The last table is the trace data written per 10 s. If you were given a suspect time, take a slice that starts 30 s after it. The baseline slice is the same length, 40 s before the suspect time, with the same traffic. Both must lie inside the trace.

Write down: `fault_time` (start of the suspect slice, HH:MM:SS), `base_time` (start of the baseline slice, HH:MM:SS).

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `times_chosen` | both times are chosen |  | go to `measure` |

### Step 3. Run the tool on the slices. (`measure`)

```
extract_slice.sh $TRACE <day> <base_time> 20 $WORK/b.txt $EV
extract_slice.sh $TRACE <day> <fault_time> 20 $WORK/f.txt $EV
busy_orphans.py $WORK/b.txt $WORK/f.txt 20
```

One table and one VERDICT line. A process that only appeared in the suspect slice is not counted.

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `yes` | the tool reads BUSY PROCESSES ARE LEFT BEHIND (ORPHANS) | `VERDICT: BUSY PROCESSES ARE LEFT BEHIND (ORPHANS) ...` | go to `report` Root cause **confirmed** (`orphan_procs`). |
| `no` | the tool reads NO BUSY ORPHANS | `VERDICT: NO BUSY ORPHANS ...` | **Stop.** No sign of this fault in the slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: orphan_procs. Copy the VERDICT line. Fix: Stop the leftover processes; make the job stop its helpers (a process group, a cgroup, a subreaper that kills them).

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 15 of 15** (c 3/3, go 3/3, java 3/3, node 3/3, python 3/3); healthy twins 0 of 5 fired; reversed 0 of 20 fired.
- **On all 1498 runs:** 0 of the 1478 other runs fired.
- The bars and every later change are in the tool's header, with the reason.
