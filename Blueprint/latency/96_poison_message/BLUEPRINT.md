<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: a consumer is stuck on one bad message, failing and retrying it without end (poison message)

| | |
|---|---|
| Problem class | Dependencies (queue) |
| Root cause this blueprint confirms or rejects | One queue item always fails; it is put back at the head and taken again at once, so the consumer repeats the same failure and the queue behind it waits. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** A queue stops draining; the consumer is busy and logs the same error again and again.

**Status.** Calibrated on its own v4 runs (9 of 9 found: c 3/3, go 3/3, python 3/3; healthy twins 0 of 3 fired) and swept on all 1498 runs (0 other runs fired). Not run by an agent yet.

## Part 1. Background

`repeat_error.py` counts, per thread of a process seen in the baseline, message writes (16 bytes or more) now and the process's before, and the share of the same size (the same line).

Problems that look similar:

- A slow consumer (blueprint 64): the consumer works slowly but on new items, no repeated line.
- A retry storm (blueprint 61): retries go to a remote service.

## Part 2. What you need

| Script | What it does | Usage |
|---|---|---|
| `idx_summary.py` | Date, span, health | `idx_summary.py <trace_dir> [--rate SECONDS]` |
| `extract_slice.sh` | Cuts one slice with the events you name | `extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'` |
| `repeat_error.py` | Per thread, message writes (16+ bytes) now and before and the share of the same size; the verdict | `repeat_error.py <baseline_slice> <fault_slice> <secs>` |

`EV='syscall_entry_write|sched_switch'`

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
repeat_error.py $WORK/b.txt $WORK/f.txt 20
```

One table and one VERDICT line. A process that only appeared in the suspect slice is not counted.

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `yes` | the tool reads A CONSUMER REPEATS THE SAME FAILURE | `VERDICT: A CONSUMER REPEATS THE SAME FAILURE ...` | go to `report` Root cause **confirmed** (`poison_message`). |
| `no` | the tool reads NO REPEATED FAILURE | `VERDICT: NO REPEATED FAILURE ...` | **Stop.** No sign of this fault in the slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: poison_message. Copy the VERDICT line. Fix: Move the failing item to a dead-letter queue after a few tries; fix the input or the bug it hits.

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 9 of 9** (c 3/3, go 3/3, python 3/3); healthy twins 0 of 3 fired; reversed 0 of 12 fired (before the post-sweep change).
- **On all 1498 runs:** 0 of the 1486 other runs fired.
- The bars and every later change are in the tool's header, with the reason.
