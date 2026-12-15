<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: a long-running process keeps taking memory from the kernel and never gives it back (slow memory leak)

| | |
|---|---|
| Problem class | Memory (leak) |
| Root cause this blueprint confirms or rejects | The program takes a little more memory every second (mmap, brk) and returns none of it, while its work does not change. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** A process's memory grows steadily over minutes or hours until it hits a limit, with no change in load.

**Status.** Calibrated on its own v4 runs (9 of 9 found: c 3/3, go 3/3, python 3/3; healthy twins 0 of 3 fired) and swept on all 1498 runs (5 other runs fired: mtu_blackhole 2; slow_consumer 2; svc_mem_cap 1). Not run by an agent yet.

## Part 1. Background

`mem_growth.py` sums, per process seen in the baseline, anonymous memory mapped minus memory unmapped plus heap growth, now and before, whether it grows steadily across the slice at a slow rate, and whether its work (scheduling activity) stayed the same.

Problems that look similar:

- Negative dentries (blueprint 84): kernel memory grows, the program's own does not.
- An unbounded cache (blueprint 24): also growth; its blueprint tells a cache from a leak.
- Requests piling up in memory during a slowdown: the program grows while its work falls; this tool asks for the work unchanged. A consumer whose queue backs up while it keeps working looks the same: check whether a queue is growing.

## Part 2. What you need

| Script | What it does | Usage |
|---|---|---|
| `idx_summary.py` | Date, span, health | `idx_summary.py <trace_dir> [--rate SECONDS]` |
| `extract_slice.sh` | Cuts one slice with the events you name | `extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'` |
| `mem_growth.py` | Per process, net anonymous memory growth now and before, its steadiness and the process's work now and before; the verdict | `mem_growth.py <baseline_slice> <fault_slice> <secs>` |

`EV='syscall_(entry|exit)_(mmap|munmap|brk)|sched_switch'`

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
mem_growth.py $WORK/b.txt $WORK/f.txt 20
```

One table and one VERDICT line. A process that only appeared in the suspect slice is not counted.

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `yes` | the tool reads A PROCESS KEEPS TAKING MEMORY AND NEVER RETURNS IT | `VERDICT: A PROCESS KEEPS TAKING MEMORY AND NEVER RETURNS IT ...` | go to `report` Root cause **confirmed** (`slow_memory_leak`). |
| `no` | the tool reads NO STEADY MEMORY GROWTH | `VERDICT: NO STEADY MEMORY GROWTH ...` | **Stop.** No sign of this fault in the slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: slow_memory_leak. Copy the VERDICT line. Fix: Find the allocation that is never freed (heap profiler on the running process); restart as a stopgap.

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 9 of 9** (c 3/3, go 3/3, python 3/3); healthy twins 0 of 3 fired; reversed 0 of 12 fired (before the post-sweep change).
- **On all 1498 runs:** 5 of the 1486 other runs fired (mtu_blackhole 2; slow_consumer 2; svc_mem_cap 1); each is named in RESULTS.md and the look-alikes above.
- The bars and every later change are in the tool's header, with the reason.
