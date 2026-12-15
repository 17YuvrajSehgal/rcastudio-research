<!-- Generated from blueprint.yaml by Blueprint/agent/bp_render.py. Edit the yaml, not this file. -->
# Blueprint: a cache emptied all at once sends every request to the backend together (cache stampede)

| | |
|---|---|
| Problem class | Dependencies (cache) |
| Root cause this blueprint confirms or rejects | Many cache entries expire or are flushed at the same time, so all requests miss together and hit the backend in a burst, again and again. |
| Evidence | An LTTng kernel trace only |
| Not used | Logs, metrics, spans, source code |

**When to use this.** A backend sees periodic load spikes and its latency rises inside them, while the front traffic is steady.

**Status.** Calibrated on its own v4 runs (8 of 9 found: c 3/3, go 2/3, python 3/3; healthy twins 0 of 3 fired) and swept on all 1498 runs (1 other runs fired: conn_pool_exhaustion 1). Go fault run 3 is missed: its steady socket writes (median 135 a second) make its bursts only x2.8 the median; not tuned further, a looser bar would fit this one run. Not run by an agent yet.

## Part 1. Background

`call_bursts.py` counts, per application process seen in the baseline (host services such as the DNS resolver and the container runtime are not counted), backend calls (connect, sendto, and write to a descriptor above 2) per second, the bursts among them and the baseline's busiest second.

Problems that look similar:

- A retry storm (blueprint 61): calls repeat after failures, with errors.
- Connection churn (blueprint 45): steady extra connects, not bursts.

## Part 2. What you need

| Script | What it does | Usage |
|---|---|---|
| `idx_summary.py` | Date, span, health | `idx_summary.py <trace_dir> [--rate SECONDS]` |
| `extract_slice.sh` | Cuts one slice with the events you name | `extract_slice.sh <trace_dir> <date> <time> <secs> <out> '<regex>'` |
| `call_bursts.py` | Per application process (host services not counted), backend calls per second, bursts and the baseline peak; the verdict | `call_bursts.py <baseline_slice> <fault_slice> <secs>` |

`EV='syscall_entry_(connect|sendto|write)|sched_switch'`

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
call_bursts.py $WORK/b.txt $WORK/f.txt 20
```

One table and one VERDICT line. A process that only appeared in the suspect slice is not counted.

| The step ends with | When | Verdict line | Then |
|---|---|---|---|
| `yes` | the tool reads BACKEND CALLS COME IN STAMPEDES | `VERDICT: BACKEND CALLS COME IN STAMPEDES ...` | go to `report` Root cause **confirmed** (`cache_stampede`). |
| `no` | the tool reads NO CALL BURSTS | `VERDICT: NO CALL BURSTS ...` | **Stop.** No sign of this fault in the slices. Not this fault. Root cause **rejected**. |

### Report

fault_type: cache_stampede. Copy the VERDICT line. Fix: Spread cache expiry (jitter), refresh entries before they expire, let one request refill a key (request coalescing).

## Part 4. Measured, and limits

- Per-run lines: `RESULTS.md` next to this file.
- **Own runs: 8 of 9** (c 3/3, go 2/3, python 3/3); healthy twins 0 of 3 fired; reversed 0 of 12 fired (before the post-sweep change).
- **On all 1498 runs:** 1 of the 1486 other runs fired (conn_pool_exhaustion 1); each is named in RESULTS.md and the look-alikes above.
- The bars and every later change are in the tool's header, with the reason.
