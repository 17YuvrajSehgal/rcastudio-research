<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: a program looks up names that do not exist at a huge rate, filling kernel memory with negative dentries (slab growth)

| | |
|---|---|
| Problem class | Memory (kernel slab) |
| Root cause this blueprint confirms or rejects | Each failed name lookup leaves a negative dentry in kernel memory; a program that looks up new non-existent names without end grows the slab charged to its group while its own memory stays flat. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** A container's memory grows and it gets near its limit, but the program's own memory is flat; the host's slab (dentry) is large.

**Status.** Calibrated on its own v4 runs (9 of 9 found: c 3/3, go 3/3, python 3/3; healthy twins 0 of 3 fired) and swept on all 1498 runs (0 other runs fired). Not run by an agent yet.

## Part 1. Background

`neg_lookups.py` counts, per process seen in the baseline, stat-type and open calls failing with ENOENT (-2), now and before.

Problems that look similar:

- A slow memory leak (blueprint 98): the program's own mappings grow.
- A file scan (blueprint 70): existing files are opened, the lookups succeed.

## Part 2. What you need

| Script | What it does | Usage |
|---|---|---|
| `idx_summary.py` | Date, span, health | `idx_summary.py <trace_dir> [--rate SECONDS]` |
| `extract_slice.sh` | Cuts one slice with the events you name | `extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'` |
| `neg_lookups.py` | Per process, failed name lookups now and before; the verdict | `neg_lookups.py <baseline_slice> <fault_slice> <secs>` |

`EV='syscall_exit_(newfstatat|statx|newlstat|openat|open|access|faccessat)|sched_switch'`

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
neg_lookups.py $WORK/b.txt $WORK/f.txt 20
```

One table and one VERDICT line. A process that only appeared in the suspect slice is not counted.

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `yes` | the tool reads NEGATIVE LOOKUPS FILL KERNEL MEMORY | `VERDICT: NEGATIVE LOOKUPS FILL KERNEL MEMORY ...` | go to `report` Root cause **confirmed** (`slab_growth`). |
| `no` | the tool reads NO NEGATIVE-LOOKUP STORM | `VERDICT: NO NEGATIVE-LOOKUP STORM ...` | **Stop.** No sign of this fault in the slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: slab_growth. Copy the VERDICT line. Fix: Stop the program probing non-existent names (cache the answer, use one known path); limit negative dentries (newer kernels) or drop caches as a stopgap.

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 9 of 9** (c 3/3, go 3/3, python 3/3); healthy twins 0 of 3 fired; reversed 0 of 12 fired.
- **On all 1498 runs:** 0 of the 1486 other runs fired.
- The bars and every later change are in the tool's header, with the reason.
