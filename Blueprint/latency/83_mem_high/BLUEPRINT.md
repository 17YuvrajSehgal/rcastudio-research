<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: a program is throttled by its memory group's soft limit (memory.high)

| | |
|---|---|
| Problem class | Memory (cgroup) |
| Root cause this blueprint confirms or rejects | The memory group's soft limit (memory.high) is below what the program uses; the kernel makes the program's own threads reclaim group memory on each allocation and may make them sleep; nothing is killed. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** A containerised program slows down, its memory sits just at a limit, and there are no OOM kills.

**Status.** Calibrated on its own v4 runs (9 of 9 found: c 3/3, go 3/3, python 3/3; healthy twins 0 of 3 fired) and swept on all 1498 runs (27 other runs fired: mem_cap 15; page_cache_stolen 9; swap_thrash 3). Not run by an agent yet.

## Part 1. Background

`memcg_throttle.py` counts, per process seen in the baseline, memory-group reclaims in its own threads and their time, now and before, and SIGKILLs in the slice.

Problems that look similar:

- A hard memory limit (blueprint 4): the same reclaim, but the OOM killer ends processes; this tool stands aside when it sees kills. A hard limit that reclaims WITHOUT killing looks the same: then the trace cannot tell memory.high from memory.max; read the group's memory.high and memory.max.
- Page cache pushed out or swap thrashing inside the group (blueprints 67, 68): the same reclaim appears in the program's threads; those blueprints check who pushes and whether pages go to swap.

## Part 2. What you need

| Script | What it does | Usage |
|---|---|---|
| `idx_summary.py` | Date, span, health | `idx_summary.py <trace_dir> [--rate SECONDS]` |
| `extract_slice.sh` | Cuts one slice with the events you name | `extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'` |
| `memcg_throttle.py` | Per process, memory-group reclaims in its threads now and before, and kills in the slice; the verdict | `memcg_throttle.py <baseline_slice> <fault_slice> <secs>` |

`EV='mm_vmscan_memcg_reclaim_(begin|end)|signal_generate|sched_switch'`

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
memcg_throttle.py $WORK/b.txt $WORK/f.txt 20
```

One table and one VERDICT line. A process that only appeared in the suspect slice is not counted.

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `yes` | the tool reads THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT | `VERDICT: THROTTLED BY ITS MEMORY GROUP'S SOFT LIMIT ...` | go to `report` Root cause **confirmed** (`mem_high`). |
| `no` | the tool reads NOT A SOFT-LIMIT THROTTLE | `VERDICT: NOT A SOFT-LIMIT THROTTLE ...` | **Stop.** No sign of this fault in the slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: mem_high. Copy the VERDICT line. Fix: Raise memory.high for the group (or remove it) to fit the working set; reduce the program's memory.

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 9 of 9** (c 3/3, go 3/3, python 3/3); healthy twins 0 of 3 fired; reversed 0 of 12 fired.
- **On all 1498 runs:** 27 of the 1486 other runs fired (mem_cap 15; page_cache_stolen 9; swap_thrash 3); each is named in RESULTS.md and the look-alikes above.
- The bars and every later change are in the tool's header, with the reason.
