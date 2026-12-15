<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: a program cannot add an inotify watch because the user's watch limit is used up

| | |
|---|---|
| Problem class | Kernel resources (file watches) |
| Root cause this blueprint confirms or rejects | Inotify watches are added and never removed, so the user's limit (fs.inotify.max_user_watches) is used up and inotify_add_watch fails with ENOSPC. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** File watching (config reload, hot reload, log tailing, a file sync) stops working with 'no space left on device' while the disk is fine.

**Status.** Calibrated on its own v4 runs (12 of 12 found: c 3/3, go 3/3, node 3/3, python 3/3; healthy twins 0 of 4 fired) and swept on all 1498 runs (0 other runs fired). Not run by an agent yet.

## Part 1. Background

`watch_fail.py` counts, per process seen in the baseline, inotify_add_watch calls failing with ENOSPC (-28), now and before.

Problems that look similar:

- A semaphore limit (blueprint 75): the same error, from semget.
- A full disk (blueprint 73): creates and writes fail, not inotify_add_watch.

## Part 2. What you need

| Script | What it does | Usage |
|---|---|---|
| `idx_summary.py` | Date, span, health | `idx_summary.py <trace_dir> [--rate SECONDS]` |
| `extract_slice.sh` | Cuts one slice with the events you name | `extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'` |
| `watch_fail.py` | Per process, inotify_add_watch calls failing with ENOSPC now and before; the verdict | `watch_fail.py <baseline_slice> <fault_slice> <secs>` |

`EV='syscall_exit_(inotify_add_watch|inotify_rm_watch)|sched_switch'`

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
watch_fail.py $WORK/b.txt $WORK/f.txt 20
```

One table and one VERDICT line. A process that only appeared in the suspect slice is not counted.

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `yes` | the tool reads INOTIFY WATCHES ARE USED UP | `VERDICT: INOTIFY WATCHES ARE USED UP ...` | go to `report` Root cause **confirmed** (`inotify_limit`). |
| `no` | the tool reads NO INOTIFY LIMIT HIT | `VERDICT: NO INOTIFY LIMIT HIT ...` | **Stop.** No sign of this fault in the slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: inotify_limit. Copy the VERDICT line. Fix: Find the process holding the watches (/proc/*/fdinfo) and fix it to remove them; raise fs.inotify.max_user_watches only as a stopgap.

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 12 of 12** (c 3/3, go 3/3, node 3/3, python 3/3); healthy twins 0 of 4 fired; reversed 0 of 16 fired.
- **On all 1498 runs:** 0 of the 1482 other runs fired.
- The bars and every later change are in the tool's header, with the reason.
