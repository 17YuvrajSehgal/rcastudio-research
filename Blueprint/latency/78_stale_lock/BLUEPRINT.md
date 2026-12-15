<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: a lock file is left behind, so every taker keeps failing to create it (stale lock)

| | |
|---|---|
| Problem class | Locks (file) |
| Root cause this blueprint confirms or rejects | A lock is taken by creating a file with O_CREAT|O_EXCL; its holder ended without removing it, so every later create fails with EEXIST and the takers wait or give up although no one holds it. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** Jobs or workers wait for a lock forever, or report 'lock held', although the process that took it is gone.

**Status.** Calibrated on its own v4 runs (12 of 15 found: c 3/3, go 3/3, java 3/3, node 0/3, python 3/3; healthy twins 0 of 5 fired) and swept on all 1498 runs (0 other runs fired). Node misses all 3: Ubuntu's libuv sends Node's file operations through io_uring and the kernel profile has no io_uring events, so the failing creates are not in the trace (a data limit, not a bar). Not run by an agent yet.

## Part 1. Background

`lock_exists.py` counts, per process seen in the baseline, create calls (openat, open, creat, mkdir) failing with EEXIST (-17), now and before.

Problems that look similar:

- A mutex held too long or never released (blueprints 14, 25): the wait is in futex or flock, with a holder alive.
- A file lock held too long (blueprint 85): flock calls wait, they do not fail.

## Part 2. What you need

| Script | What it does | Usage |
|---|---|---|
| `idx_summary.py` | Date, span, health | `idx_summary.py <trace_dir> [--rate SECONDS]` |
| `extract_slice.sh` | Cuts one slice with the events you name | `extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'` |
| `lock_exists.py` | Per process, create calls failing with EEXIST now and before; the verdict | `lock_exists.py <baseline_slice> <fault_slice> <secs>` |

`EV='syscall_exit_(openat|open|creat|mkdir|mkdirat)|sched_switch'`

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
lock_exists.py $WORK/b.txt $WORK/f.txt 20
```

One table and one VERDICT line. A process that only appeared in the suspect slice is not counted.

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `yes` | the tool reads A LOCK FILE IS ALREADY THERE | `VERDICT: A LOCK FILE IS ALREADY THERE ...` | go to `report` Root cause **confirmed** (`stale_lock`). |
| `no` | the tool reads NO STALE LOCK | `VERDICT: NO STALE LOCK ...` | **Stop.** No sign of this fault in the slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: stale_lock. Copy the VERDICT line. Fix: Remove the stale lock file after checking no process holds it; make the lock carry the holder's pid and check it, or use flock (freed when the holder dies).

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 12 of 15** (c 3/3, go 3/3, java 3/3, node 0/3, python 3/3); healthy twins 0 of 5 fired; reversed 0 of 20 fired.
- **On all 1498 runs:** 0 of the 1478 other runs fired.
- The bars and every later change are in the tool's header, with the reason.
